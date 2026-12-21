# 将 20XX-原文题目.txt 的每篇原文按段落-句子切分并编号 -> 20XX-分句.txt
# 段落 = 空行分隔的块；docx 年份（2018-2021）一行一段，块内用接续规则合并人工断行；
# PDF 年份（2022）块内全部行直接合并。
$ErrorActionPreference = 'Stop'
$srcDir = Join-Path $PSScriptRoot '..'

$abbrevs = 'Mr|Mrs|Ms|Dr|Prof|St|U\.S|U\.K|e\.g|i\.e|etc|vs|No|Fig|Inc|Co|Ltd|Jr|Sr|approx|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec'
$abbrevRe = "(?<=($abbrevs))\.(?=\s)"
$apos = [string][char]39
$splitRe = "(?<=[.!?][`"$apos\u2019\u201d\)\]]*)\s+(?=[A-Z`"$apos\u2018\u201c0-9(])"

function Split-Sentences([string]$para) {
    $p = $para -replace '\s+', ' '
    $protected = New-Object System.Collections.Generic.List[string]
    $p2 = [regex]::Replace($p, $abbrevRe, {
        param($m)
        $protected.Add($m.Value)
        return '§'
    })
    $parts = [regex]::Split($p2, $splitRe)
    $result = @()
    $k = 0
    foreach ($pt in $parts) {
        if ($pt.Trim().Length -eq 0) { continue }
        $pt2 = [regex]::Replace($pt, '§', {
            param($m)
            if ($k -lt $protected.Count) { return $protected[$k++] }
            return '.'
        })
        $result += $pt2.Trim()
    }
    return $result
}

foreach ($y in 2018,2019,2020,2021,2022) {
    $lines = Get-Content -LiteralPath (Join-Path $srcDir "$y-原文题目.txt") -Encoding UTF8
    $texts = @{}
    $cur = 0
    $block = New-Object System.Collections.Generic.List[string]

    function Flush-Block {
        param($texts, $cur, $block, $y)
        if ($cur -eq 0 -or $block.Count -eq 0) { $block.Clear(); return }
        if (-not $texts.ContainsKey($cur)) { $texts[$cur] = New-Object System.Collections.Generic.List[string] }
        if ($y -eq 2022) {
            # PDF 折行：整块合并
            $para = (($block | ForEach-Object { $_.Trim() }) -join ' ')
        } else {
            # docx：一行一段，遇人工断行（无句末标点/以连字符结尾+下行小写开头）接续
            $para = $null
            foreach ($l in $block) {
                $t = $l.Trim()
                if ($para -eq $null) { $para = $t; continue }
                $endAbbrev = $para -match "(?i)(U\.S|U\.K|Mr|Mrs|Ms|Dr|Prof|St|etc|No|Inc|Co|Ltd|Jr|Sr)\.\s*$"
                if ($para -match '[-–—]\s*$' -or ($para -notmatch '[.!?][`"$apos\u2019\)\]]*\s*$' -and $t -match '^[a-z(`"$apos]') -and -not $endAbbrev) {
                    $para = $para -replace '\s*[-–—]\s*$', ' – '
                    $para += ' ' + $t
                } else {
                    $texts[$cur].Add($para)
                    $para = $t
                }
            }
            if ($para) { $texts[$cur].Add($para) }
            $block.Clear()
            return
        }
        $texts[$cur].Add($para)
        $block.Clear()
    }

    foreach ($ln in $lines) {
        if ($ln -match '^== Text ([1-4]) ==') {
            Flush-Block $texts $cur $block $y
            $cur = [int]$Matches[1]
            if (-not $texts.ContainsKey($cur)) { $texts[$cur] = New-Object System.Collections.Generic.List[string] }
            continue
        }
        if ($ln -match '^-- Text|^Q\d|^[A-D]\.|^####') {
            Flush-Block $texts $cur $block $y
            continue
        }
        if ($ln.Trim().Length -eq 0) {
            Flush-Block $texts $cur $block $y
            continue
        }
        if ($cur -gt 0) {
            $t = $ln -replace '＄', '$'
            $block.Add($t)
        }
    }
    Flush-Block $texts $cur $block $y

    $sb = New-Object System.Text.StringBuilder
    [void]$sb.AppendLine("#### $y 年英语二 阅读 分句（Text1~4）")
    $totalSentences = 0
    foreach ($t in 1..4) {
        [void]$sb.AppendLine("")
        [void]$sb.AppendLine("== Text $t ==")
        $paraNo = 0
        foreach ($p in $texts[$t]) {
            $paraNo++
            [void]$sb.AppendLine("## Para $paraNo")
            $sents = Split-Sentences $p
            $totalSentences += $sents.Count
            $n = 0
            foreach ($s in $sents) {
                $n++
                [void]$sb.AppendLine("$n. $s")
            }
        }
    }
    $outPath = Join-Path $srcDir "$y-分句.txt"
    [System.IO.File]::WriteAllText($outPath, $sb.ToString(), (New-Object System.Text.UTF8Encoding($false)))
    "WROTE $outPath  sentences=$totalSentences"
    foreach ($t in 1..4) { "  Text $t paras=$($texts[$t].Count)" }
}
