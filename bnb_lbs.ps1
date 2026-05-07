. .\schedule_calc.ps1
function Show-Prefixes($prefixes){ foreach($pr in $prefixes){ Relax-LB $pr | Select-Object Prefix,Time,Lprefix,Lrel,LB,Seg } }
Write-Host 'Level 1'; Show-Prefixes @(@(1),@(2),@(3),@(4),@(5)) | Format-Table -AutoSize
Write-Host 'Children of 2'; Show-Prefixes @(@(2,1),@(2,3),@(2,4),@(2,5)) | Format-Table -AutoSize
Write-Host 'Children of 2,3'; Show-Prefixes @(@(2,3,1),@(2,3,4),@(2,3,5)) | Format-Table -AutoSize
Write-Host 'Children of 2,3,1'; foreach($pr in @(@(2,3,1,4),@(2,3,1,5))){ $remain=@($jobs|?{$pr -notcontains $_}); $full=@($pr)+@($remain); Eval-Schedule $full | Select Seq,Lmax,Detail }
Write-Host 'Children of 1'; Show-Prefixes @(@(1,2),@(1,3),@(1,4),@(1,5)) | Format-Table -AutoSize
Write-Host 'Children of 1,2'; Show-Prefixes @(@(1,2,3),@(1,2,4),@(1,2,5)) | Format-Table -AutoSize
