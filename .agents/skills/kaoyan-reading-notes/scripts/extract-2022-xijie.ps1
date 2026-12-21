# 从 2022 年真题逐题细解 PDF 的英汉对照中重建阅读原文与题目（clean 版）
# 输出: 2022-原文题目.txt
$ErrorActionPreference = 'Stop'
$srcDir = Join-Path $PSScriptRoot '..'
$c = Get-Content -LiteralPath (Join-Path $env:TEMP '2022_xijie.txt') -Encoding UTF8

# 左右栏切分：取第一个 >=6 连续空格之前的部分；若仍有中文则从首个汉字截断
function Left-Col([string]$line) {
    $m = [regex]::Match($line, '^(\S.*?\S?)\s{6,}')
    if ($m.Success) { $r = $m.Groups[1].Value.Trim() } else { $r = $line.Trim() }
    $r = [regex]::Replace($r, '[一-龥].*$', '')
    return $r.Trim()
}

# 英文行清理：去段落标记与 OCR 残影
function Clean-En([string]$t) {
    if ($t -match '^\[') {
        $t2 = [regex]::Replace($t, '^\[[^\]]*\]', '')
        if ($t2 -match '^\[') { $t2 = [regex]::Replace($t2, '^\[[^ ]*', '') }
        $t = $t2
        $t = [regex]::Replace($t, '^[^A-Za-z]+', '')          # 去 ❶/©/®/«/0 等残影
        if ($t -match '^(.)\1') { $t = $t.Substring(1) }      # 叠字去重（SSch- -> Sch-）
    }
    $t = $t -replace '[\u2460-\u24FF\u2776-\u277F]', ''
    $t = $t -replace '[­\u00AD]', ''                           # 软连字符
    $t = $t -replace '\s+', ' '                                # 压缩空白
    return $t.Trim()
}

# 已知丢失首字母的修补（OCR 把首字母并进段落标记）
$capFix = @{
    'a recent sunny day'   = 'On a recent sunny day'
    'ne in three'          = 'One in three'
    'he researchers investigated' = 'The researchers investigated'
}

$script:passages = @()
$allStarts = @{}
for ($i = 0; $i -lt $c.Count; $i++) {
    if ($c[$i] -match '英汉对照') { $allStarts[$i] = $true }
}
$boundaries = @($allStarts.Keys | Sort-Object)
foreach ($t in 1..4) {
    # 定位 英汉对照 -> 下一篇英汉对照 或 篇章结构
    $start = -1; $end = -1
    $found = $false
    for ($i = 0; $i -lt $c.Count; $i++) {
        if ($c[$i] -match "^\s*Text $t\s*$") { $found = $true; continue }
        if ($found -and $c[$i] -match '英汉对照') { $start = $i; break }
    }
    $nextStart = $null
    foreach ($b in $boundaries) { if ($b -gt $start) { $nextStart = $b; break } }
    $regionEnd = if ($nextStart) { $nextStart } else { $c.Count }
    for ($i = $start; $i -lt $regionEnd; $i++) {
        if ($c[$i] -match '篇章结构') { $end = $i; break }
    }
    if ($end -lt 0) { $end = $regionEnd }
    "Text $t : 英汉对照 @$start .. 篇章结构 @$end"

    $paras = New-Object System.Collections.Generic.List[string]
    $curPara = $null
    for ($i = $start; $i -lt $end; $i++) {
        $e = Left-Col $c[$i]
        if ($e.Length -eq 0) { continue }
        if ($e -match '[一-龥]') { continue }                    # 纯中文/混排中文行跳过
        if ($e -match '^\d+\s*$') { continue }                   # 页码
        if ($e -match '^(配套|命题分析|题目设置)') { continue }
        $e = Clean-En $e
        if ($e.Length -eq 0) { continue }
        if ($e -match '^\[') { $e = Clean-En $e }
        foreach ($k in $capFix.Keys) {
            if ($e -like "$k*") { $e = $capFix[$k] + $e.Substring($k.Length); break }
        }
        if ($curPara -eq $null) { $curPara = $e }
        else { $curPara += ' ' + $e }
        # 段落以 [N] 标记开始；标记行已在 Clean-En 中去除，故按原行是否含 [ 判断新段
        if ($c[$i] -match '^\s*\[') {
            if ($curPara -and $curPara -ne $e) { }
        }
    }
    # 重新按 [N] 标记切段
    $paras = New-Object System.Collections.Generic.List[string]
    $curPara = $null
    $nextIsNew = $false
    for ($i = $start; $i -lt $end; $i++) {
        $raw = $c[$i]
        if ($raw -match '^\s*\[\S*\]?\s*$') {          # 裸 [N] 标记行：下一行开新段
            if ($curPara) { $paras.Add($curPara); $curPara = $null }
            $nextIsNew = $true
            continue
        }
        $e = Left-Col $raw
        if ($e.Length -eq 0 -or $e -match '^\d+\s*$') { continue }
        $e = Clean-En $e
        if ($e.Length -eq 0) { continue }
        foreach ($k in $capFix.Keys) {
            if ($e -like "$k*") { $e = $capFix[$k] + $e.Substring($k.Length); break }
        }
        $isNew = $nextIsNew -or $raw -match '^\s*\[' 
        $nextIsNew = $false
        if ($isNew) {
            if ($curPara) { $paras.Add($curPara) }
            $curPara = $e
        } else {
            if ($curPara) { $curPara += ' ' + $e } else { $curPara = $e }
        }
    }
    if ($curPara) { $paras.Add($curPara) }
    $script:passages += ,@($t, ($paras -join "`n"))
    "Text $t : $($paras.Count) paragraphs"
}

# 题目：NN. 题干（可跨行）+ 4 个 X. 选项
$script:questions = @()
$curText = 0
for ($i = 0; $i -lt $c.Count; $i++) {
    $raw = $c[$i]
    if ($raw -match '^\s*Text ([1-4])\s*$') { $curText = [int]$Matches[1]; continue }
    $left = Left-Col $raw
    if ($left -match '^(\d{2})\.\s+(.+)$') {
        $qNum = [int]$Matches[1]
        if ($qNum -lt 21 -or $qNum -gt 40) { continue }
        $stem = $Matches[2]
        $opts = @()
        $j = $i + 1
        while ($j -lt $c.Count -and $opts.Count -lt 4) {
            $rl = $c[$j]
            if ($rl -match '^\s*Text [1-4]\s*$') { break }
            $ll = Left-Col $rl
            if ($ll -match '^([A-D])\.\s+(.+)$') {
                $ot = $Matches[2]
                $ot = $ot -replace '\s*[yv]\s*$', ''
                $opts += ,@($Matches[1], $ot.Trim())
                $j++
                continue
            }
            if ($ll -match '^\d{2}\.' -or $ll -match '^【') { break }
            if ($ll -match '[一-龥]') { $j++; continue }        # 中文列/出处列
            if ($ll -match '^(配套|选项出处)') { $j++; continue }
            # 题干续行（如 "to suggest______ ."）
            $c2 = $ll -replace '_{2,}', '' -replace '[-—]\s*$', '' -replace '\s+\.\s*$', '' -replace '\s*\d+\s*$', ''
            if ($c2.Length -gt 0) { $stem += ' ' + $c2.Trim() }
            $j++
        }
        $stem = $stem -replace '_+', '' -replace '\.\s*$', '' -replace '\s*[-—]\s*$', '' -replace '\s*\d+\s*$', ''
        $stem = $stem -replace '\*', "'"
        $stem = $stem -replace '\s*•.*$', '' -replace '\s*[-•■]+\s*$', '' -replace '\s*[A-D]\s*[；;]\s*$', '' -replace '\s+[A-D]\s*$', ''
        $stem = ($stem -split '\s+') -join ' '
        if ($opts.Count -ge 4) {
            $optStr = ($opts | ForEach-Object { "{0}. {1}" -f $_[0], $_[1] }) -join " | "
            $script:questions += ,@($curText, "Q$qNum : $stem`n$optStr")
        } else {
            "WARN: Q$qNum options=$($opts.Count) stem=[$stem]"
        }
    }
}
"questions: $($script:questions.Count)"
if ($script:questions.Count -gt 0) {
    "DEBUG first entry: [$($script:questions[0][1])]"
}

$sb = New-Object System.Text.StringBuilder
[void]$sb.AppendLine("#### 2022 年考研英语二真题 阅读 Part A（Text1~4）")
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
$outPath = Join-Path $srcDir '2022-原文题目.txt'
[System.IO.File]::WriteAllText($outPath, $sb.ToString(), (New-Object System.Text.UTF8Encoding($false)))
"WROTE $outPath"
foreach ($q in $script:questions) {
    "  Text $($q[0]): " + ((($q[1] -split "`n") | Where-Object { $_ -match '^Q' }) -join ' | ')
}
