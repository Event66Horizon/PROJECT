$jobs = 1..5
$r = @{1=0;2=2;3=14;4=27;5=40}
$p = @{1=6;2=18;3=10;4=17;5=16}
$d = @{1=27;2=22;3=23;4=61;5=59}
function Eval-Schedule($seq) {
  $t=0; $lmax=-999
  $parts=@()
  foreach($j in $seq){ $s=[Math]::Max($t,$r[$j]); $c=$s+$p[$j]; $l=$c-$d[$j]; if($l -gt $lmax){$lmax=$l}; $parts += "J${j}:$s-$c L=$l"; $t=$c }
  [pscustomobject]@{Seq=($seq -join ','); Lmax=$lmax; Detail=($parts -join '; ')}
}
function Prefix-State($prefix){
  $t=0; $lmax=-999
  foreach($j in $prefix){ $s=[Math]::Max($t,$r[$j]); $c=$s+$p[$j]; $l=$c-$d[$j]; if($l -gt $lmax){$lmax=$l}; $t=$c }
  if($prefix.Count -eq 0){$lmax=-999}
  [pscustomobject]@{Time=$t; Lprefix=$lmax}
}
function Relax-LB($prefix){
  $st=Prefix-State $prefix
  $uns = @($jobs | Where-Object { $prefix -notcontains $_ })
  $remaining=@{}; foreach($j in $uns){$remaining[$j]=$p[$j]}
  $t=$st.Time; $lrel=-999; $done=@(); $segments=@()
  while($remaining.Count -gt 0){
    $avail = @($remaining.Keys | Where-Object { $r[$_] -le $t } | Sort-Object { $d[$_] })
    if($avail.Count -eq 0){ $t = (@($remaining.Keys | ForEach-Object {$r[$_]} | Where-Object {$_ -gt $t}) | Measure-Object -Minimum).Minimum; continue }
    $j=$avail[0]
    $futureReleases=@($remaining.Keys | Where-Object { $r[$_] -gt $t } | ForEach-Object {$r[$_]})
    if($futureReleases.Count){ $nextRel = ($futureReleases | Measure-Object -Minimum).Minimum } else { $nextRel = [double]::PositiveInfinity }
    $finish=$t+$remaining[$j]
    if($nextRel -lt $finish -and (@($remaining.Keys | Where-Object { $r[$_] -eq $nextRel -and $d[$_] -lt $d[$j] }).Count -gt 0)){
      $segments += "J${j}:$t-$nextRel"
      $remaining[$j] -= ($nextRel-$t); $t=$nextRel
    } else {
      $segments += "J${j}:$t-$finish"
      $t=$finish; $l=$t-$d[$j]; if($l -gt $lrel){$lrel=$l}; $remaining.Remove($j)
    }
  }
  $lb=[Math]::Max($st.Lprefix,$lrel)
  [pscustomobject]@{Prefix=($prefix -join ','); Time=$st.Time; Lprefix=$st.Lprefix; Lrel=$lrel; LB=$lb; Seg=($segments -join '; ')}
}
function Permute($arr) {
 if($arr.Count -eq 0){,@()} else { foreach($x in $arr){ foreach($rest in Permute @($arr | Where-Object {$_ -ne $x})){ ,(@($x)+@($rest)) } } }
}
$all = foreach($perm in Permute $jobs){ Eval-Schedule $perm }
$all | Sort-Object Lmax,Seq | Select-Object -First 15 | Format-Table -AutoSize
