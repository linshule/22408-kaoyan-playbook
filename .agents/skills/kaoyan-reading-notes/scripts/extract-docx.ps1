# 从真题 docx（word/document.xml）提取阅读 Part A（Text1~4 原文 + 21-40 题）
# 题干在 docx 中无编号，按"以 ?/？/__/尾部 . 结尾 + 词数<=22"识别；题号按 Text 序号自动编号 21-40
# 用法: pwsh -File extract-docx.ps1 <年份>
param([int]$Year)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem
$srcDir = Join-Path $PSScriptRoot '..'
$root = (Get-ChildItem -Directory (Join-Path $srcDir '..\..') | Select-Object -First 1).FullName

$docx = Get-ChildItem -LiteralPath $root -Recurse -File | Where-Object { $_.Name -match "^$Year`年考研英语二真题\.docx$" } | Select-Object -First 1
if (-not $docx) { throw "docx not found for $Year" }

$zip = [System.IO.Compression.ZipFile]::OpenRead($docx.FullName)
$entry = $zip.Entries | Where-Object FullName -eq 'word/document.xml'
if (-not $entry) { $zip.Dispose(); throw "document.xml not found in $($docx.Name)" }
$reader = New-Object System.IO.StreamReader($entry.Open(), [System.Text.Encoding]::UTF8)
$xml = $reader.ReadToEnd(); $reader.Close(); $zip.Dispose()

$xml = $xml -replace '<w:tab[^>]*/>', ' '
$text = [regex]::Replace($xml, '<w:p[ >]', "`n<w:p ")
$text = [regex]::Replace($text, '<[^>]+>', '')
$text = [System.Net.WebUtility]::HtmlDecode($text)
$lines = @($text -split "`n" | ForEach-Object { $_.Trim() } | Where-Object { $_.Length -gt 0 })
"docx lines: $($lines.Count)"

# 定位 Text 1 与 Part B
$t1 = -1
for ($i = 0; $i -lt $lines.Count; $i++) { if ($lines[$i] -match '^Text\s*1\s*$') { $t1 = $i; break } }
if ($t1 -lt 0) { throw "Text 1 not found" }
$pb = -1
for ($i = $t1; $i -lt $lines.Count; $i++) { if ($lines[$i] -match '^Part\s*B') { $pb = $i; break } }
if ($pb -lt 0) { $pb = $lines.Count }
"t1=$t1 pb=$pb"

function Is-Stem([string]$s) {
    $wc = ($s -split '\s+').Count
    if ($s -match '_{2,}|__') { return $true }
    if ($s -match '\s+[\.。]\s*$' -and $s -notmatch '^[A-Za-z]+\.\s') { if ($wc -le 22) { return $true } }
    if ($s -match '[?？]\s*$') { if ($wc -le 22) { return $true } }
    if ($s -match '\-\-\s*$') { return $true }
    return $false
}

$script:passages = @()
$script:questions = @()
$script:currentText = 0
$script:seenTexts = @{}
$script:pendParas = New-Object System.Collections.Generic.List[string]
$script:qBuf = New-Object System.Collections.Generic.List[string]
$script:qIdx = 0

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

$i = $t1
$skipUntilNextText = $false
while ($i -lt $pb) {
    $ln = $lines[$i]
    if ($ln -match '^Text\s*([1-4])\s*$') {
        $tNo = [int]$Matches[1]
        if ($script:seenTexts.ContainsKey($tNo)) {
            # 重复段（2021 docx 源文件问题）：跳到下一个 Text 标记
            $skipUntilNextText = $true
            $i++
            continue
        }
        $skipUntilNextText = $false
        $script:seenTexts[$tNo] = $true
        Flush-Pending
        $script:currentText = $tNo
        $script:qIdx = 0
        $i++
        continue
    }
    if ($skipUntilNextText) { $i++; continue }
    if ((Is-Stem $ln) -and $script:currentText -gt 0) {
        $stem = $ln
        $i++
        $opts = @()
        while ($i -lt $pb -and $opts.Count -lt 4) {
            $l = $lines[$i]
            if ($l -match '^Text\s*[1-4]\s*$') { break }
            $wc = ($l -split '\s+').Count
            if ($wc -le 9) {
                # 短行：选项（即使以 ? 结尾也算选项，2019 Q35 选项）
                $opts += ,@([char](65 + $opts.Count), $l)
                $i++
                continue
            }
            if ((Is-Stem $l)) { break }
            break
        }
        if ($opts.Count -ge 4) {
            $script:qIdx++
            $qNum = 20 + ($script:currentText - 1) * 5 + $script:qIdx
            $stem2 = $stem -replace '\s+[\.。]\s*$', '' -replace '_{2,}\s*$', '' -replace '\s*--\s*$', ''
            $script:qBuf.Add("Q$qNum : $stem2")
            $script:qBuf.Add((($opts | ForEach-Object { "{0}. {1}" -f $_[0], $_[1] }) -join " | "))
        } else {
            $script:pendParas.Add($stem)
            foreach ($o in $opts) { $script:pendParas.Add("$($o[0]). $($o[1])") }
        }
        continue
    }
    if ($script:currentText -gt 0) {
        $script:pendParas.Add($ln)
    }
    $i++
}
Flush-Pending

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
"WROTE $outPath  passages=$($script:passages.Count) questions=$($script:questions.Count) qTotal=$((($script:questions | ForEach-Object { (($_[1] -split "`n") | Where-Object { $_ -match '^Q' }).Count }) | Measure-Object -Sum).Sum)"
foreach ($q in $script:questions) {
    "  Text $($q[0]): " + ((($q[1] -split "`n") | Where-Object { $_ -match '^Q' }) -join ' | ')
}
