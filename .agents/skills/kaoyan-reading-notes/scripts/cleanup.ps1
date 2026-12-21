# 语料最终清理：
#  1) 2018-2021（docx 版）：全角标点规范化、缺空格修复、' s 修复、双空格压缩
#  2) 2022：正文取 PDF 版（修复 OCR 残影），题目取逐题细解版（已干净），合并输出
$ErrorActionPreference = 'Stop'
$srcDir = Join-Path $PSScriptRoot '..'

# ---------- 通用标点规范化 ----------
function Normalize-Punct([string]$t) {
    $t = $t -replace '，', ', ' -replace '；', '; ' -replace '：', ': '
    $t = $t -replace '。', '. '
    $t = $t -replace '？', '?'
    $t = $t -replace '(?<=[a-z])\.(?=[A-Z])', '. '      # 句号后缺空格（headlines.In -> headlines. In）
    $t = $t -replace "'\s+", "'"                          # ' s -> 's
    $t = $t -replace '[“”]', '"'                          # 弯引号 -> 直引号
    $t = $t -replace '\s{2,}', ' '                        # 压缩空白
    return $t.Trim()
}

# ---------- 1) 2018-2021 ----------
foreach ($y in 2018,2019,2020,2021) {
    $f = Join-Path $srcDir "$y-原文题目.txt"
    $lines = Get-Content -LiteralPath $f -Encoding UTF8
    $out = New-Object System.Collections.Generic.List[string]
    foreach ($ln in $lines) {
        $t = $ln
        if ($t -notmatch '^(== Text|-- Text|####)') {
            $t = Normalize-Punct $t
            # 题干/正文尾部 " ." 与 "  ." 清理
            $t = $t -replace '\s+\.\s*$', ''
        }
        $out.Add($t)
    }
    [System.IO.File]::WriteAllLines($f, $out, (New-Object System.Text.UTF8Encoding($false)))
    "cleaned $y"
}

# ---------- 2) 2022 ----------
$pdfExtract = Get-Content -LiteralPath (Join-Path $srcDir '2022-原文题目.txt') -Encoding UTF8
$xjFile  = Get-Content -LiteralPath (Join-Path $srcDir '2022-题目-逐题细解.txt') -Encoding UTF8

$softHyphen = [string][char]0x00AD

function Fix-2022Text([string]$t) {
    $t = $t -replace '[“”]', '"'
    $t = $t.Replace('o f ', 'of ')
    $t = $t.Replace("'T m excited about our progress,5,", "'I'm excited about our progress,'")
    $t = $t.Replace('^^', '"')
    $t = $t.Replace('agricultoal', 'agricultural')
    $t = $t.Replace('fhistrated', 'frustrated')
    $t = $t.Replace("students9 ", "students' ")
    $t = $t.Replace("assistants9 ", "assistants' ")
    $t = $t.Replace("products9", "products'")
    $t = $t.Replace('5O-minute', '50-minute')
    $t = $t.Replace('Schwitzgebefs', "Schwitzgebel's")
    $t = $t.Replace('W eiss', 'Weiss')
    $t = $t.Replace('agriculture- special', 'agriculture – special')
    $t = $t.Replace("''I'm excited", "'I'm excited")
    $t = $t.Replace('" They ', '"They ')
    $t = $t.Replace('"unretirees"- those', '"unretirees" – those')
    $t = $t.Replace('retiring- said', 'retiring – said')
    $t = $t.Replace('evolving,said', 'evolving," said')
    $t = $t.Replace('retiring,Weiss', 'retiring," Weiss')
    $t = $t.Replace('intervention,Schwitzgebel', 'intervention," Schwitzgebel')
    $t = $t.Replace('"digital deception.', '"digital deception."')
    $t = $t.Replace('dark patterns- this means', 'dark patterns – this means')
    $t = $t.Replace('semester- nearly', 'semester – nearly')
    $t = $t.Replace('45 percent- and', '45 percent – and')
    $t = $t.Replace('Schwitzgebel- who had predicted no effect- will', 'Schwitzgebel – who had predicted no effect – will')
    $t = $t.Replace('influence-classmates', 'influence – classmates')
    $t = $t.Replace('co authors', 'co-authors')
    $t = $t.Replace('decision making ability', 'decision-making ability')
    $t = $t.Replace(",'dark patterns", ', "dark patterns"')
    $t = $t.Replace(', "' + [string][char]39 + 'dark patterns"', ', "dark patterns"')   # , "'dark patterns
    $t = $t.Replace('using confusing language', 'using "confusing language')
    $t = $t.Replace('continue working past retirement.', 'continue working past retirement."')
    $t = $t.Replace('Many people believe they can''t retire.', 'Many people believe they can''t retire."')
    # 断行- 与 -断行 -> – 断行
    $t = [regex]::Replace($t, '([a-z])\s+-\s+([a-z])', '$1 – $2')
    $t = [regex]::Replace($t, '\$\s+(?=\d)', '$')
    if ($t.Contains($softHyphen)) {
        $t = [regex]::Replace($t, "([a-z])$softHyphen([a-z])", '$1-$2')
        $t = $t.Replace($softHyphen, '')
    }
    $t = $t -replace '\s{2,}', ' '
    return $t.Trim()
}

# 按块（空行分隔）合并 PDF 折行，块级修复
$blocks = New-Object System.Collections.Generic.List[System.Collections.Generic.List[string]]
$curBlock = $null
foreach ($ln in $pdfExtract) {
    if ($ln -match '^== Text|^-- Text|^####') {
        if ($curBlock) { $blocks.Add($curBlock); $curBlock = $null }
        $blocks.Add((New-Object System.Collections.Generic.List[string]))  # 标记行作为独立块（首行）
        $blocks[$blocks.Count - 1].Add($ln)
        continue
    }
    if ($ln.Trim().Length -eq 0) {
        if ($curBlock) { $blocks.Add($curBlock); $curBlock = $null }
        continue
    }
    if ($curBlock -eq $null) { $curBlock = New-Object System.Collections.Generic.List[string] }
    $curBlock.Add($ln)
}
if ($curBlock) { $blocks.Add($curBlock) }

$body = New-Object System.Collections.Generic.List[string]
$prevText = ''
$pendingStray = $false
foreach ($blk in $blocks) {
    if ($blk.Count -eq 0) { continue }
    $first = $blk[0]
    if ($first -match '^(== Text|-- Text|####)') { $body.Add($first); continue }
    # 题目残片直接丢弃
    if ($first -match '^Q\d+ :|^ED\]|^[A-D]\. [A-D] ') { continue }
    $joined = (($blk | ForEach-Object { $_.Trim() }) -join ' ')
    if ($joined -match '^quickly, says Julie Stanton') {
        # 残影行：并入前一段（若前一段是 Text 1 的句子则补全）
        if ($body.Count -gt 0 -and $body[$body.Count - 1] -match 'tough to define\s*$') {
            $body[$body.Count - 1] = $body[$body.Count - 1].TrimEnd() + ' ' + $joined
        }
        continue
    }
    $fixed = Fix-2022Text $joined
    $body.Add($fixed)
}
# 补全 Text1 Para5 缺失的半句
for ($i = 0; $i -lt $body.Count; $i++) {
    if ($body[$i] -match 'tough to define State University Brandywine\.') {
        $body[$i] = $body[$i] -replace 'tough to define State University Brandywine\.', 'tough to define quickly, says Julie Stanton, associate professor of agricultural economics at Pennsylvania State University Brandywine.'
    }
}

# 合并输出：正文 + 逐题细解题（正文段落之间用空行分隔）
$merged = New-Object System.Collections.Generic.List[string]
$merged.Add('#### 2022 年考研英语二真题 阅读 Part A（Text1~4）')
$cur = $null
$firstPara = $true
foreach ($ln in $body) {
    if ($ln -match '^== Text') { $cur = 'body'; $firstPara = $true; $merged.Add($ln); continue }
    if ($ln -match '^-- Text|^####') { $cur = 'q'; continue }
    if ($cur -eq 'body') {
        if (-not $firstPara) { $merged.Add('') }
        $firstPara = $false
        $merged.Add($ln)
    }
}
$inQ = $false
foreach ($q in $xjFile) {
    if ($q -match '^-- Text') { $inQ = $true; $merged.Add($q); continue }
    if ($inQ -and ($q -match '^Q\d|^[A-D]\.')) { $merged.Add($q) }
}
[System.IO.File]::WriteAllLines((Join-Path $srcDir '2022-原文题目.txt'), $merged, (New-Object System.Text.UTF8Encoding($false)))
"merged 2022"
