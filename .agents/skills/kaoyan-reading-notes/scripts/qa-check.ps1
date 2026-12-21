# QA 校验脚本：检查 阅读精讲\20XX-TextN.md 的结构完整性
# 检查项：
#  1. 句子条目数 == 分句文件句子数；编号连续
#  2. 五件套齐全（原文/译文/重点词汇/重点语法/通俗讲解）
#  3. 段落数 == 分句文件段落数
#  4. 答案速览表 == 答案速查.txt
#  5. 题目解析数 == 5；每题含 干扰项排除
param([string]$Base = '')
$ErrorActionPreference = 'Continue'
if (-not $Base) { $Base = Join-Path $PSScriptRoot '..\..' }   # 默认：脚本位于 <项目>/_sources/tools 下
$base = $Base
$src = Join-Path $base '_sources'

$allOk = $true
foreach ($y in 2018,2019,2020,2021,2022) {
    foreach ($t in 1..4) {
        $f = Join-Path $base "$y-Text$t.md"
        $issues = @()
        if (-not (Test-Path -LiteralPath $f)) { "FAIL $y-Text$t : 文件不存在"; $allOk = $false; continue }
        $c = Get-Content -LiteralPath $f -Encoding UTF8

        # 1. 句子条目：编号连续 + 内容完整性（每个分句原文应能在文件中找到子串）
        $sents = @($c | Select-String -Pattern '^#### 句子 (\d+)' | ForEach-Object { [int]$_.Matches[0].Groups[1].Value })
        $srcSents = @(Get-Content -LiteralPath (Join-Path $src "分句-$y-Text$t.txt") -Encoding UTF8 | Select-String -Pattern '^(\d+)\.\s(.+)$' | ForEach-Object { $_.Matches[0].Groups[2].Value.Trim() })
        for ($i = 0; $i -lt $sents.Count; $i++) { if ($sents[$i] -ne ($i + 1)) { $issues += "句子编号不连续: $($sents -join ',')"; break } }
        $fileText = $c -join "`n"
        $fileTextN = $fileText -replace '[\u2018\u2019\u201A\u201C\u201D]', "'" -replace '\s+', ' '
        $missing = 0
        foreach ($ss in $srcSents) {
            $ssN = $ss -replace '[\u2018\u2019\u201A\u201C\u201D]', "'" -replace '\s+', ' '
            $probeN = $ssN.Substring(0, [Math]::Min(40, $ssN.Length))
            if (-not $fileTextN.Contains($probeN)) { $missing++; if ($missing -le 3) { $issues += "分句未覆盖: [$($ss.Substring(0, [Math]::Min(40, $ss.Length)))]..." } }
        }
        if ($missing -gt 0) { $issues += "共 $missing 个分句在文中找不到（可能有改写/合并）" }

        # 2. 五件套
        foreach ($tag in '原文','译文','重点词汇','重点语法','通俗讲解') {
            $n = @($c | Select-String -Pattern "^(\*\*$tag\*\*|\| $tag \|)").Count
            if ($n -lt $sents.Count) { $issues += "五件套[$tag] 只有 $n 处（句子数 $($sents.Count)）" }
        }

        # 3. 段落数（允许 ±1 差异，仅提示）
        $paras = @($c | Select-String -Pattern '^### Para \d+').Count
        $expParas = @(Get-Content -LiteralPath (Join-Path $src "分句-$y-Text$t.txt") -Encoding UTF8 | Select-String -Pattern '^## Para').Count
        if ([Math]::Abs($paras - $expParas) -gt 1) { $issues += "段落数 $paras != 期望 $expParas（±1）" }

        # 4. 答案速览（按年份区块取答案）
        $keyText = (Get-Content -LiteralPath (Join-Path $src '答案速查.txt') -Encoding UTF8)
        $yearIdx = -1
        for ($k = 0; $k -lt $keyText.Count; $k++) { if ($keyText[$k] -match "^==== $y ====") { $yearIdx = $k; break } }
        $keyLine = ''
        for ($k = $yearIdx + 1; $k -lt $keyText.Count; $k++) {
            if ($keyText[$k] -match "^Text ${t}:") { $keyLine = $keyText[$k]; break }
            if ($keyText[$k] -match '^====') { break }
        }
        $key = @()
        if ($keyLine) {
            $m = [regex]::Matches($keyLine, '(\d+)\.([A-D])')
            foreach ($mm in $m) { $key += $mm.Groups[2].Value }
        }
        $tableLetters = @($c | Select-String -Pattern '^\| \d{2} \| ([A-D]) \|' | ForEach-Object { $_.Matches[0].Groups[1].Value })
        if (($tableLetters -join '') -ne ($key -join '')) { $issues += "答案速览 [$($tableLetters -join '')] != 期望 [$($key -join '')]" }

        # 5. 题目解析
        $qas = @($c | Select-String -Pattern '^### 题目 (\d{2})').Count
        if ($qas -ne 5) { $issues += "题目解析数 $qas != 5" }
        foreach ($q in 1..5) {
            $qno = 20 + ($t - 1) * 5 + $q
            $lines = @($c | Select-String -Pattern "^### 题目 $qno\b")
            if ($lines.Count -eq 0) { $issues += "缺少题目 $qno 解析" }
            else {
                $start = $lines[0].LineNumber - 1
                $end = $c.Count
                $next = @($c | Select-String -Pattern "^### 题目 \d{2}" | Where-Object { $_.LineNumber -gt $start + 1 } | Select-Object -First 1)
                if ($next) { $end = $next[0].LineNumber - 2 }
                $block = $c[$start..$end] -join "`n"
                if ($block -notmatch '干扰项排除') { $issues += "题目 $qno 缺少 [干扰项排除]" }
                $correctLetter = $key[$q - 1]
                if ($correctLetter) {
                    foreach ($opt in 'A','B','C','D') {
                        if ($opt -ne $correctLetter -and $block -notmatch "$opt 错在哪") {
                            $issues += "题目 $qno 缺少选项 $opt 的排除分析"
                        }
                    }
                }
            }
        }

        if ($issues.Count -gt 0) {
            "FAIL $y-Text$t :"
            $issues | ForEach-Object { "    - $_" }
            $allOk = $false
        } else {
            "OK   $y-Text$t : $($sents.Count)句 $paras段 答案[$($tableLetters -join '')]"
        }
    }
}
"==== 结果: $(if ($allOk) {'全部通过'} else {'存在问题'}) ===="
