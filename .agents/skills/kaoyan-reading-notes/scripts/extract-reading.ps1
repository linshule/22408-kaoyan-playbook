# 从 pdftotext 提取的真题全文中切出阅读 Part A（Text1~4 原文 + 21-40 题）
# 用法: pwsh -File extract-reading.ps1 <年份>
param([int]$Year)

$ErrorActionPreference = 'Stop'
$srcDir = Join-Path $PSScriptRoot '..'
$full = Get-Content -LiteralPath (Join-Path $srcDir "$Year-真题全文.txt") -Encoding UTF8

# 统一选项行样式: "A. xxx" / "[A ] xxx" / "[AJ xxx" / "[A] xxx"（字母 A-H，E-H 为文本层错标）
$optRe = '^\s*[\[\(]?([A-Ha-h])\s*[\.\)\]J]+\s*(.+)$'

# 1) 定位阅读区：第一个 'Text 1' 到 40. 题之后（含选项）
$t1Idx = -1
for ($i = 0; $i -lt $full.Count; $i++) {
    if ($full[$i] -match '^\s*Text\s*1\s*$') { $t1Idx = $i; break }
}
if ($t1Idx -lt 0) { throw "Text 1 not found in $Year" }
$q40Idx = -1
for ($i = $t1Idx; $i -lt $full.Count; $i++) {
    if ($full[$i] -match '^\s*40\.') { $q40Idx = $i; break }
}
if ($q40Idx -lt 0) { throw "Q40 not found in $Year" }
$endIdx = $q40Idx
$optCount = 0
for ($i = $q40Idx + 1; $i -lt $full.Count -and $optCount -lt 4; $i++) {
    if ($full[$i].Trim().Length -eq 0) { continue }
    if ($full[$i] -match $optRe) { $optCount++; $endIdx = $i }
}
$raw = $full[$t1Idx..$endIdx]

# 2) 行清理（保留空行用于段落分隔；空行同时用于题干/选项间的空隙）
$clean = @()
foreach ($ln in $raw) {
    $t = $ln.Trim()
    if ($t -match '^[•·*°()\d\s\-—\.]+$') { continue }
    if ($t -match '^\s*\d+\s*$') { continue }
    $t = [regex]::Replace($t, '\[\d+\]', '')
    $letters = ([regex]::Matches($t, '[A-Za-z]')).Count
    if ($t.Length -gt 0 -and $letters -lt 3 -and $t -notmatch '^\d+\.') { continue }
    $clean += $t
}

# 3) 切分
$script:passages = @()
$script:questions = @()   # 每项: @(textNo, "Q21: ...\nA. ... | B. ... | ...")
$script:currentText = 0
$script:pendParas = New-Object System.Collections.Generic.List[string]
$script:qBuf = New-Object System.Collections.Generic.List[string]

function Flush-Pending {
    if ($script:pendParas.Count -gt 0) {
        $script:passages += ,@($script:currentText, ($script:pendParas -join "`n"))
        $script:pendParas.Clear()
    }
    if ($script:qBuf.Count -gt 0) {
        $script:questions += ,@($script:currentText, ($script:qBuf -join "`n"))
        $script:qBuf.Clear()
    }
}

function Norm-Letter([string]$c) {
    # E-H -> A-D（PDF 文本层错标）
    switch ($c.ToUpper()) {
        'E' { return 'A' }
        'F' { return 'B' }
        'G' { return 'C' }
        'H' { return 'D' }
        default { return $c.ToUpper() }
    }
}

$i = 0
$n = $clean.Count
while ($i -lt $n) {
    $ln = $clean[$i]
    if ($ln -match '^Text\s*([1-4])\s*$') {
        Flush-Pending
        $script:currentText = [int]$Matches[1]
        $i++
        continue
    }
    if ($ln -match '^(\d{2})\.\s*(.+)$') {
        $qNum = $Matches[1]
        $stem = $Matches[2]
        $i++
        # 题干续行：跳过空行；遇到选项行/下一题/文本标记即停
        while ($i -lt $n) {
            $l = $clean[$i]
            if ($l.Trim().Length -eq 0) { $i++; continue }
            if ($l -match $optRe -or $l -match '^\d{2}\.' -or $l -match '^Text\s*[1-4]\s*$') { break }
            $stem += ' ' + $l.Trim()
            $i++
        }
        # 选项行：跳过空行；取最多 4 个
        $opts = @()
        while ($i -lt $n -and $opts.Count -lt 4) {
            $l = $clean[$i]
            if ($l.Trim().Length -eq 0) { $i++; continue }
            if ($l -match $optRe) {
                $letter = Norm-Letter $Matches[1]
                $txt = [regex]::Replace($Matches[2], '^\s*(?:[A-Ha-h][\.\)]?\s*)+', '')
                $opts += ,@($letter, $txt.Trim())
                $i++
                continue
            }
            break
        }
        if ($opts.Count -ge 4) {
            $script:qBuf.Add("Q$qNum : $stem")
            $script:qBuf.Add((($opts | ForEach-Object { "{0}. {1}" -f $_[0], $_[1] }) -join " | "))
        } else {
            # 选项不全：作为正文（应不会发生；保险起见）
            $script:pendParas.Add("Q$qNum : $stem $((($opts | ForEach-Object { "{0}. {1}" -f $_[0], $_[1] }) -join ' '))")
        }
        continue
    }
    if ($script:currentText -gt 0) {
        $script:pendParas.Add($ln)
    }
    $i++
}
Flush-Pending

# 4) 写出
$sb = New-Object System.Text.StringBuilder
[void]$sb.AppendLine("#### $Year 年考研英语二真题 阅读 Part A（Text1~4）")
foreach ($p in $script:passages) {
    [void]$sb.AppendLine("")
    [void]$sb.AppendLine("== Text $($p[0]) ==")
    [void]$sb.AppendLine($p[1])
}
foreach ($q in $script:questions) {
    [void]$sb.AppendLine("")
    [void]$sb.AppendLine("-- Text $($q[0]) --")
    [void]$sb.AppendLine($q[1])
}
$outPath = Join-Path $srcDir "$Year-原文题目.txt"
[System.IO.File]::WriteAllText($outPath, $sb.ToString(), (New-Object System.Text.UTF8Encoding($false)))
"WROTE $outPath  passages=$($script:passages.Count) questions=$($script:questions.Count)"
foreach ($q in $script:questions) {
    "  Text $($q[0]): " + ((($q[1] -split "`n") | Where-Object { $_ -match '^Q' }) -join ' | ')
}
