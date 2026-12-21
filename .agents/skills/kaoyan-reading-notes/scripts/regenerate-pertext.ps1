# 重新生成 per-text 分句/题目文件（处理 xijie 格式重复的 "-- Text N --" 标记）
$ErrorActionPreference = 'Stop'
$srcDir = Join-Path $PSScriptRoot '..'

foreach ($y in 2018,2019,2020,2021,2022) {
    # 分句
    $c = Get-Content -LiteralPath (Join-Path $srcDir "$y-分句.txt") -Encoding UTF8
    $cur = 0
    $buf = New-Object System.Collections.Generic.List[string]
    foreach ($ln in $c) {
        if ($ln -match '^== Text (\d) ==') {
            if ($cur -gt 0) { [System.IO.File]::WriteAllLines((Join-Path $srcDir "分句-$y-Text$cur.txt"), $buf, (New-Object System.Text.UTF8Encoding($false))) }
            $cur = [int]$Matches[1]; $buf.Clear(); continue
        }
        if ($cur -gt 0) { $buf.Add($ln) }
    }
    if ($cur -gt 0) { [System.IO.File]::WriteAllLines((Join-Path $srcDir "分句-$y-Text$cur.txt"), $buf, (New-Object System.Text.UTF8Encoding($false))) }

    # 题目：仅当 Text 编号变化时才切换缓冲区
    $c2 = Get-Content -LiteralPath (Join-Path $srcDir "$y-原文题目.txt") -Encoding UTF8
    $cur2 = 0
    $buf2 = New-Object System.Collections.Generic.List[string]
    foreach ($ln in $c2) {
        if ($ln -match '^-- Text (\d) --') {
            $newNo = [int]$Matches[1]
            if ($cur2 -gt 0 -and $newNo -ne $cur2) {
                [System.IO.File]::WriteAllLines((Join-Path $srcDir "题目-$y-Text$cur2.txt"), $buf2, (New-Object System.Text.UTF8Encoding($false)))
                $buf2.Clear()
            }
            $cur2 = $newNo
            continue
        }
        if ($cur2 -gt 0 -and ($ln -match '^Q\d|^[A-D]\.')) { $buf2.Add($ln) }
    }
    if ($cur2 -gt 0) { [System.IO.File]::WriteAllLines((Join-Path $srcDir "题目-$y-Text$cur2.txt"), $buf2, (New-Object System.Text.UTF8Encoding($false))) }
    "regenerated $y"
}
# 验证：每题文件应有 5 个 Q
foreach ($y in 2018,2019,2020,2021,2022) {
    foreach ($t in 1..4) {
        $n = @(Get-Content -LiteralPath (Join-Path $srcDir "题目-$y-Text$t.txt") -Encoding UTF8 | Select-String -Pattern '^Q\d').Count
        $sn = @(Get-Content -LiteralPath (Join-Path $srcDir "分句-$y-Text$t.txt") -Encoding UTF8 | Select-String -Pattern '^\d+\. ').Count
        $pn = @(Get-Content -LiteralPath (Join-Path $srcDir "分句-$y-Text$t.txt") -Encoding UTF8 | Select-String -Pattern '^## Para').Count
        if ($n -ne 5) { "!! $y-Text$t 题目数=$n" }
        "$y-Text$t : 题目=$n 句子=$sn 段落=$pn"
    }
}