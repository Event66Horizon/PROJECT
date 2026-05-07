using System;
using System.IO;
using System.Text;
using System.Text.RegularExpressions;
using System.Collections.Generic;
using System.IO.Compression;
using System.Linq;

public static class SimplePdfTextExtractor
{
    static Encoding Latin1 = Encoding.GetEncoding(28591);
    class PdfObj { public int Id; public string Body=""; public byte[] Stream; public string StreamText=""; }
    class TextItem { public double X; public double Y; public string Text=""; }

    public static void ExtractToFile(string pdfPath, string outPath)
    {
        var bytes = File.ReadAllBytes(pdfPath);
        var all = Latin1.GetString(bytes);
        var objects = ParseObjects(all, bytes);
        var cmaps = new Dictionary<int, Dictionary<int,string>>();
        foreach (var kv in objects)
        {
            var txt = kv.Value.StreamText;
            if (txt.Contains("begincmap")) cmaps[kv.Key] = ParseCMap(txt);
        }
        var fontMaps = new Dictionary<int, Dictionary<int,string>>();
        foreach (var kv in objects)
        {
            var m = Regex.Match(kv.Value.Body, @"/ToUnicode\s+(\d+)\s+0\s+R");
            Dictionary<int,string> cmap;
            if (m.Success && cmaps.TryGetValue(int.Parse(m.Groups[1].Value), out cmap))
                fontMaps[kv.Key] = cmap;
        }
        var pageIds = new List<int>();
        foreach (Match m in Regex.Matches(all, @"(?s)(\d+)\s+0\s+obj(?:(?!endobj).)*?/Type\s*/Page(?!s)(?:(?!endobj).)*?endobj"))
            pageIds.Add(int.Parse(m.Groups[1].Value));

        var sb = new StringBuilder();
        int pageNo = 1;
        foreach (var pageId in pageIds)
        {
            PdfObj page;
            if (!objects.TryGetValue(pageId, out page)) continue;
            var fonts = GetPageFonts(page.Body, objects);
            var contentIds = GetContentIds(page.Body);
            sb.AppendLine("\n===== PAGE " + (pageNo++) + " =====");
            foreach (var cid in contentIds)
            {
                PdfObj content;
                if (!objects.TryGetValue(cid, out content) || content.StreamText.Length == 0) continue;
                var items = ExtractItems(content.StreamText, fonts, fontMaps);
                sb.AppendLine(FormatItems(items));
            }
        }
        File.WriteAllText(outPath, sb.ToString(), Encoding.UTF8);
    }

    static Dictionary<int,PdfObj> ParseObjects(string all, byte[] allBytes)
    {
        var dict = new Dictionary<int,PdfObj>();
        foreach (Match m in Regex.Matches(all, @"(?s)(\d+)\s+0\s+obj(.*?)endobj"))
        {
            int id = int.Parse(m.Groups[1].Value);
            string body = m.Groups[2].Value;
            var obj = new PdfObj{Id=id, Body=body};
            int sidx = body.IndexOf("stream", StringComparison.Ordinal);
            if (sidx >= 0)
            {
                int absStart = m.Groups[2].Index + sidx + 6;
                if (absStart + 1 < allBytes.Length && allBytes[absStart] == 13 && allBytes[absStart+1] == 10) absStart += 2;
                else if (absStart < allBytes.Length && (allBytes[absStart] == 10 || allBytes[absStart] == 13)) absStart += 1;
                int eRel = body.IndexOf("endstream", sidx, StringComparison.Ordinal);
                if (eRel > sidx)
                {
                    int absEnd = m.Groups[2].Index + eRel;
                    int len = absEnd - absStart;
                    if (len > 0)
                    {
                        obj.Stream = new byte[len];
                        Array.Copy(allBytes, absStart, obj.Stream, 0, len);
                        byte[] dec = Inflate(obj.Stream) ?? obj.Stream;
                        obj.StreamText = Latin1.GetString(dec);
                    }
                }
            }
            dict[id] = obj;
        }
        return dict;
    }

    static byte[] Inflate(byte[] data)
    {
        foreach (int offset in new int[] {0,2})
        {
            try
            {
                using (var input = new MemoryStream(data, offset, data.Length-offset))
                using (var ds = new DeflateStream(input, CompressionMode.Decompress))
                using (var output = new MemoryStream())
                {
                    ds.CopyTo(output);
                    if (output.Length > 0) return output.ToArray();
                }
            } catch {}
        }
        return null;
    }

    static Dictionary<int,string> ParseCMap(string txt)
    {
        var map = new Dictionary<int,string>();
        foreach (Match m in Regex.Matches(txt, @"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f ]+)>", RegexOptions.Multiline))
        {
            int start = Convert.ToInt32(m.Groups[1].Value, 16);
            int end = Convert.ToInt32(m.Groups[2].Value, 16);
            var uni = HexToUtf16(m.Groups[3].Value);
            if (uni.Length == 0) continue;
            int firstCodepoint = char.ConvertToUtf32(uni, 0);
            for (int c=start; c<=end; c++)
            {
                string val;
                if (start == end) val = uni;
                else val = char.ConvertFromUtf32(firstCodepoint + (c-start));
                map[c] = val;
            }
        }
        foreach (Match m in Regex.Matches(txt, @"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f ]+)>", RegexOptions.Multiline))
        {
            int code = Convert.ToInt32(m.Groups[1].Value, 16);
            string uni = HexToUtf16(m.Groups[2].Value);
            if (uni.Length > 0) map[code] = uni;
        }
        return map;
    }

    static string HexToUtf16(string hex)
    {
        hex = Regex.Replace(hex, @"\s+", "");
        if (hex.Length % 4 != 0) return "";
        var chars = new List<char>();
        for (int i=0; i<hex.Length; i+=4) chars.Add((char)Convert.ToInt32(hex.Substring(i,4),16));
        return new string(chars.ToArray());
    }

    static Dictionary<string,int> GetPageFonts(string pageBody, Dictionary<int,PdfObj> objects)
    {
        string res = pageBody;
        var rm = Regex.Match(pageBody, @"/Resources\s+(\d+)\s+0\s+R");
        PdfObj robj;
        if (rm.Success && objects.TryGetValue(int.Parse(rm.Groups[1].Value), out robj)) res = robj.Body;
        var fonts = new Dictionary<string,int>();
        var fm = Regex.Match(res, @"(?s)/Font\s*<<(.*?)>>");
        if (fm.Success)
        {
            foreach (Match m in Regex.Matches(fm.Groups[1].Value, @"/([A-Za-z0-9]+)\s+(\d+)\s+0\s+R"))
                fonts[m.Groups[1].Value] = int.Parse(m.Groups[2].Value);
        }
        return fonts;
    }

    static List<int> GetContentIds(string pageBody)
    {
        var ids = new List<int>();
        var arr = Regex.Match(pageBody, @"(?s)/Contents\s*\[(.*?)\]");
        string src = arr.Success ? arr.Groups[1].Value : pageBody;
        foreach (Match m in Regex.Matches(src, @"(\d+)\s+0\s+R"))
        {
            if (pageBody.IndexOf("/Contents") <= m.Index + (arr.Success ? arr.Index : 0) || arr.Success)
                ids.Add(int.Parse(m.Groups[1].Value));
        }
        if (!ids.Any())
        {
            var m = Regex.Match(pageBody, @"/Contents\s+(\d+)\s+0\s+R");
            if (m.Success) ids.Add(int.Parse(m.Groups[1].Value));
        }
        return ids.Distinct().ToList();
    }

    static List<TextItem> ExtractItems(string content, Dictionary<string,int> fonts, Dictionary<int,Dictionary<int,string>> fontMaps)
    {
        var items = new List<TextItem>();
        string curFont = null;
        double x=0,y=0;
        string pattern = @"/([A-Za-z0-9]+)\s+[-+]?\d*\.?\d+\s+Tf|([-+]?\d*\.?\d+)\s+[-+]?\d*\.?\d+\s+[-+]?\d*\.?\d+\s+[-+]?\d*\.?\d+\s+([-+]?\d*\.?\d+)\s+([-+]?\d*\.?\d+)\s+Tm|\[(.*?)\]\s*TJ|(\((?:\\.|[^\\)])*\))\s*Tj";
        foreach (Match m in Regex.Matches(content, pattern, RegexOptions.Singleline))
        {
            if (m.Groups[1].Success) curFont = m.Groups[1].Value;
            else if (m.Groups[2].Success)
            {
                double.TryParse(m.Groups[3].Value, System.Globalization.NumberStyles.Any, System.Globalization.CultureInfo.InvariantCulture, out x);
                double.TryParse(m.Groups[4].Value, System.Globalization.NumberStyles.Any, System.Globalization.CultureInfo.InvariantCulture, out y);
            }
            else if (m.Groups[5].Success)
            {
                var text = DecodeTJ(m.Groups[5].Value, curFont, fonts, fontMaps);
                if (!String.IsNullOrWhiteSpace(text)) items.Add(new TextItem{X=x,Y=y,Text=text});
            }
            else if (m.Groups[6].Success)
            {
                var text = DecodeLiteral(m.Groups[6].Value.Substring(1, m.Groups[6].Value.Length-2), curFont, fonts, fontMaps);
                if (!String.IsNullOrWhiteSpace(text)) items.Add(new TextItem{X=x,Y=y,Text=text});
            }
        }
        return items;
    }

    static string DecodeTJ(string arr, string curFont, Dictionary<string,int> fonts, Dictionary<int,Dictionary<int,string>> fontMaps)
    {
        var sb = new StringBuilder();
        foreach (Match sm in Regex.Matches(arr, @"\((?:\\.|[^\\)])*\)"))
            sb.Append(DecodeLiteral(sm.Value.Substring(1, sm.Value.Length-2), curFont, fonts, fontMaps));
        return sb.ToString();
    }

    static string DecodeLiteral(string raw, string curFont, Dictionary<string,int> fonts, Dictionary<int,Dictionary<int,string>> fontMaps)
    {
        var bytes = new List<byte>();
        for (int i=0; i<raw.Length; i++)
        {
            char ch = raw[i];
            if (ch == '\\' && i+1 < raw.Length)
            {
                char n = raw[++i];
                if (n=='n') bytes.Add((byte)'\n'); else if (n=='r') bytes.Add((byte)'\r'); else if (n=='t') bytes.Add((byte)'\t');
                else if (n=='b') bytes.Add(8); else if (n=='f') bytes.Add(12);
                else if (n>='0' && n<='7')
                {
                    string oct = n.ToString(); int cnt=0;
                    while (cnt<2 && i+1<raw.Length && raw[i+1]>='0' && raw[i+1]<='7') { oct += raw[++i]; cnt++; }
                    bytes.Add((byte)Convert.ToInt32(oct,8));
                }
                else bytes.Add((byte)n);
            }
            else bytes.Add((byte)ch);
        }
        Dictionary<int,string> cmap = null;
        int fontObj;
        if (curFont != null && fonts.TryGetValue(curFont, out fontObj)) fontMaps.TryGetValue(fontObj, out cmap);
        var sb = new StringBuilder();
        foreach (byte b in bytes)
        {
            string mapped;
            if (cmap != null && cmap.TryGetValue(b, out mapped)) sb.Append(mapped);
            else sb.Append((char)b);
        }
        return sb.ToString().Replace('\t',' ');
    }

    static string FormatItems(List<TextItem> items)
    {
        var sb = new StringBuilder();
        double? lastY = null;
        foreach (var it in items)
        {
            string t = Regex.Replace(it.Text, @"\s+", " ");
            if (String.IsNullOrWhiteSpace(t)) continue;
            if (lastY.HasValue && Math.Abs(it.Y - lastY.Value) > 1.0) sb.AppendLine();
            else if (sb.Length > 0 && !Char.IsWhiteSpace(sb[sb.Length-1])) sb.Append(" ");
            sb.Append(t.Trim());
            lastY = it.Y;
        }
        return Regex.Replace(sb.ToString(), @"[ ]{2,}", " ");
    }
}
