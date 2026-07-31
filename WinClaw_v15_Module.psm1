# ============================================================
# WinClaw v1.5 验收模块 (WinClaw.Acceptance.psm1)
# ============================================================
# 模块版本：将验收脚本封装为可重用 PowerShell 模块
# 使用方式：
#   Import-Module .\WinClaw.Acceptance.psm1
#   Invoke-WinClawAcceptance -VaultRoot "C:\WinClaw_Vault"
#   Get-WinClawReport -Latest
#   Get-WinClawFailItems
# ============================================================

# 模块版本
$script:ModuleVersion = "1.5.0"

# 导出函数
function Invoke-WinClawAcceptance {
    [CmdletBinding()]
    param(
        [string]$VaultRoot = "C:\WinClaw_Vault",
        [switch]$PassThru
    )

    $script:VAULT_ROOT = $VaultRoot
    $script:REPORT_DIR = Join-Path $VaultRoot "_metrics\reports"
    $script:OUTPUT_REPORT = Join-Path $script:REPORT_DIR "acceptance_report_v15_$(Get-Date -Format 'yyyyMMdd_HHmmss').md"
    $script:EXCLUDE_DIRS = @('_archive', '.git', 'node_modules', '.obsidian', '__pycache__')
    $script:PASS = "[PASS]"
    $script:FAIL = "[FAIL]"
    $script:WARN = "[WARN]"
    $script:INFO = "[INFO]"
    $script:PASS_THRESHOLD = 0.8
    $script:checkResults = @()
    $script:failItems = @()
    $script:warnItems = @()
    $script:revisionCandidates = @()
    $script:passCount = 0
    $script:failCount = 0
    $script:warnCount = 0
    $script:infoCount = 0

    Write-Host "$($script:INFO) 初始化验收环境，验证数据源..."

    if (-not (Test-Path $script:VAULT_ROOT)) {
        Write-Host "$($script:FAIL) 仓库根目录不存在: $($script:VAULT_ROOT)"
        if ($PassThru) { return [PSCustomObject]@{ Success=$false; Error="Vault root not found" } }
        return
    }

    # --- Helper functions (module-scoped) ---
    function Safe-JoinPath {
        param([string]$Base, [string]$Sub)
        try { Join-Path $Base $Sub -ErrorAction Stop } catch { $null }
    }
    function Safe-ReadFile {
        param([string]$Path)
        try { Get-Content $Path -Raw -Encoding UTF8 -ErrorAction Stop } catch { $null }
    }
    function Safe-TestPath {
        param([string]$Path)
        try { Test-Path $Path -ErrorAction Stop } catch { $false }
    }
    function Safe-GetChildItem {
        param([string]$Path, [string]$Filter="*", [switch]$Recurse, [switch]$Directory, [switch]$File)
        try {
            $params = @{ Path=$Path; ErrorAction='SilentlyContinue' }
            if ($Filter) { $params['Filter']=$Filter }
            if ($Recurse) { $params['Recurse']=$true }
            if ($Directory) { $params['Directory']=$true }
            if ($File) { $params['File']=$true }
            Get-ChildItem @params | Where-Object {
                $item=$_; $exclude=$false
                foreach ($ex in $script:EXCLUDE_DIRS) { if ($item.FullName -match [regex]::Escape($ex)) { $exclude=$true; break } }
                -not $exclude
            }
        } catch { @() }
    }
    function Record-Check {
        param([string]$Pillar,[string]$ItemId,[string]$Description,[string]$Status,
              [string]$Evidence,[string]$WhitepaperRef,[string]$RootCause="",[string]$FixPlan="")
        $r = [PSCustomObject]@{ Pillar=$Pillar;ItemId=$ItemId;Description=$Description;Status=$Status;Evidence=$Evidence;WhitepaperRef=$WhitepaperRef;RootCause=$RootCause;FixPlan=$FixPlan }
        $script:checkResults += $r
        switch ($Status) {
            $script:FAIL { $script:failItems += $r; $script:revisionCandidates += $r; $script:failCount++ }
            $script:WARN { $script:warnItems += $r; $script:revisionCandidates += $r; $script:warnCount++ }
            $script:PASS { $script:passCount++ }
            default  { $script:infoCount++ }
        }
    }

    # --- Load data sources ---
    $linkReportPath = Join-Path $script:REPORT_DIR "link_validation_v2.json"
    $mocReportPath  = Join-Path $script:REPORT_DIR "moc_audit.json"
    $adrReportPath  = Join-Path $script:REPORT_DIR "adr_count.json"

    foreach ($rp in @($linkReportPath,$mocReportPath,$adrReportPath)) {
        if (-not (Safe-TestPath $rp)) {
            Write-Host "$($script:FAIL) 报告不存在: $rp （请先运行对应 Python 侦察兵）"
            if ($PassThru) { return [PSCustomObject]@{ Success=$false; Error="Missing report: $rp" } }
            return
        }
    }

    $linkData = Get-Content $linkReportPath -Raw -Encoding UTF8 -ErrorAction Stop | ConvertFrom-Json
    $mocData  = Get-Content $mocReportPath  -Raw -Encoding UTF8 -ErrorAction Stop | ConvertFrom-Json
    $adrData  = Get-Content $adrReportPath  -Raw -Encoding UTF8 -ErrorAction Stop | ConvertFrom-Json

    Write-Host "$($script:INFO) 数据源加载完成:"
    Write-Host "  断链: $($linkData.broken_links.Count) | 文件夹链接: $($linkData.folder_links.Count) | Historical: $($linkData.historical_links.Count)"
    Write-Host "  MOC: $($mocData.mocs_found.Count) | 孤立: $($mocData.orphaned_nodes.Count) | ADR: $($adrData.total_adrs) | ADR缺失: $($adrData.missing_numbers.Count)"

    # ============================================================
    # ZERO. 门槛项（6项）
    # ============================================================
    Write-Host "`n[ZERO] 门槛项（一票否决，共6项）"

    # Z.1
    $gi = Safe-ReadFile (Safe-JoinPath $script:VAULT_ROOT ".gitignore")
    if ($gi -and ($gi -match "_approved/")) {
        Record-Check "ZERO" "Z.1" ".gitignore配置合规" $script:FAIL "检测到排除_approved/的规则" "卷六§6.1+ADR-031" "规范理解偏差" "删除.gitignore中_approved/规则"
    } else {
        Record-Check "ZERO" "Z.1" ".gitignore配置合规" $script:PASS "未发现排除_approved/的规则" "卷六§6.1+ADR-031"
    }
    # Z.2
    if ($gi -and ($gi -match "agents/")) {
        Record-Check "ZERO" "Z.2" "agents目录Git忽略合规" $script:PASS "检测到agents/忽略规则" "卷六§6.1+ADR-031"
    } else {
        Record-Check "ZERO" "Z.2" "agents目录Git忽略合规" $script:FAIL "未检测到agents/忽略规则" "卷六§6.1+ADR-031" "未落实ADR-031" "在.gitignore添加agents/"
    }
    # Z.3
    $soul = Safe-ReadFile (Safe-JoinPath $script:VAULT_ROOT "SOUL.md")
    $soulOk = $false
    if ($soul) {
        $first500 = $soul.Substring(0,[Math]::Min(500,$soul.Length))
        $keywords = @("感知","决策","执行","验证","反思","进化")
        $mc = ($keywords | Where-Object { $first500 -match [regex]::Escape($_) }).Count
        $soulOk = $mc -ge 4
    }
    if ($soulOk) { Record-Check "ZERO" "Z.3" "六步法置顶合规" $script:PASS "SOUL.md前500字符含>=4关键词" "卷零§0.3"
    } else { Record-Check "ZERO" "Z.3" "六步法置顶合规" $script:FAIL "SOUL.md关键词不足" "卷零§0.3" "宪法锁不完整" "更新SOUL.md前500字符" }
    # Z.4
    $flc = $linkData.folder_links.Count
    if ($flc -eq 0) { Record-Check "ZERO" "Z.4" "链接格式合规" $script:PASS "0个文件夹链接" "卷三§3.2+ADR-024"
    } else { Record-Check "ZERO" "Z.4" "链接格式合规" $script:FAIL "存在$($flc)个文件夹链接" "卷三§3.2+ADR-024" "历史遗留" "改为指向MOC文件" }
    # Z.5
    $hc = $linkData.historical_links.Count
    $histPath = Safe-JoinPath $script:VAULT_ROOT "_archive"
    $histOk = $false
    if (Safe-TestPath $histPath) { $histOk = Safe-TestPath (Safe-JoinPath $histPath "historical") }
    if ($histOk -and $hc -ge 48) { Record-Check "ZERO" "Z.5" "Historical归档合规" $script:PASS "目录存在+识别$($hc)条" "卷二§2.2"
    } else { Record-Check "ZERO" "Z.5" "Historical归档合规" $script:WARN "目录:$histOk 链接:$hc" "卷二§2.2" "归档未完全落地" "确认_archive/historical可访问" }
    # Z.6
    $mc2 = $adrData.missing_numbers.Count
    if ($mc2 -eq 0) { Record-Check "ZERO" "Z.6" "ADR编号连续性" $script:PASS "无缺失" "卷六§6.3"
    } else {
        $ms = ($adrData.missing_numbers | ForEach-Object { "ADR-2026-$($_)" }) -join ", "
        Record-Check "ZERO" "Z.6" "ADR编号连续性" $script:WARN "缺失:$ms" "卷六§6.3" "编号管理不规范" "标记废弃或补文档"
    }

    # ============================================================
    # I. 物理与架构层（9项）
    # ============================================================
    Write-Host "`n[I] 物理与架构层（共9项）"

    # I.1 concepts
    if (Safe-TestPath (Safe-JoinPath $script:VAULT_ROOT "concepts")) {
        Record-Check "I" "I.1" "concepts目录合规" $script:PASS "concepts目录存在" "卷二§2.2增补"
    } else { Record-Check "I" "I.1" "concepts目录合规" $script:FAIL "concepts目录不存在" "卷二§2.2增补" "规范未落地" "创建concepts目录" }
    # I.2 三层架构
    $cfg = Safe-TestPath (Safe-JoinPath $script:VAULT_ROOT "config")
    $ws  = Safe-TestPath (Safe-JoinPath $script:VAULT_ROOT "workspace")
    $gov = Safe-TestPath (Safe-JoinPath $script:VAULT_ROOT "_governance")
    if ($cfg -and $ws -and $gov) { Record-Check "I" "I.2" "三层架构合规" $script:PASS "Config/Workspace/Vault齐全" "ADR-030"
    } else { Record-Check "I" "I.2" "三层架构合规" $script:FAIL "Cfg=$cfg Ws=$ws Gov=$gov" "ADR-030" "架构不完整" "补全缺失目录" }
    # I.3 WIP
    $stg = Safe-JoinPath $script:VAULT_ROOT "_staging"
    $wipOk = $false
    if (Safe-TestPath $stg) {
        $si = Safe-GetChildItem -Path $stg
        $nonWip = $si | Where-Object { $_.Name -ne "dev_wip" }
        $wipOk = (Safe-TestPath (Safe-JoinPath $stg "dev_wip")) -and ($nonWip.Count -eq 0)
    }
    if ($wipOk) { Record-Check "I" "I.3" "WIP路径合规" $script:PASS "_staging仅含dev_wip" "WIP-Standard-v1.0"
    } else { Record-Check "I" "I.3" "WIP路径合规" $script:FAIL "_staging不规范" "WIP-Standard-v1.0" "开发不规范" "清理并仅保留dev_wip" }
    # I.4 目录命名
    $allDirs = Safe-GetChildItem -Path $script:VAULT_ROOT -Directory -Recurse
    $invDir = $allDirs | Where-Object { $_.Name -match "[^a-zA-Z0-9_\-]" }
    if ($invDir.Count -eq 0) { Record-Check "I" "I.4" "目录命名合规" $script:PASS "全部符合[a-zA-Z0-9_-]" "卷二§2.1"
    } else { Record-Check "I" "I.4" "目录命名合规" $script:WARN "$($invDir.Count)个不规范" "卷二§2.1" "历史命名不规范" "逐步重命名" }
    # I.5 staging清空
    $stgEmpty = $false; $stgItems = $null
    if (Safe-TestPath $stg) { $stgItems = Safe-GetChildItem -Path $stg; $stgEmpty = $stgItems.Count -eq 0 }
    if ($stgEmpty) { Record-Check "I" "I.5" "_staging清空合规" $script:PASS "_staging为空" "卷二§2.2"
    } else { Record-Check "I" "I.5" "_staging清空合规" $script:WARN "$($stgItems.Count)个文件/子目录" "卷二§2.2" "未及时清理" "清理临时文件" }
    # I.6 四域
    $approved = Safe-JoinPath $script:VAULT_ROOT "_approved"
    $doms = @("contract_mgmt","procurement","bidding","finance")
    $missDom = @()
    foreach ($d in $doms) { if (-not (Safe-TestPath (Safe-JoinPath $approved $d))) { $missDom += $d } }
    if ($missDom.Count -eq 0) { Record-Check "I" "I.6" "_approved四域合规" $script:PASS "四域齐全" "卷二§2.2"
    } else { Record-Check "I" "I.6" "_approved四域合规" $script:FAIL "缺失:$($missDom -join ',')" "卷二§2.2" "业务域未创建" "创建缺失目录" }
    # I.7 tools
    if (Safe-TestPath (Safe-JoinPath $script:VAULT_ROOT "tools")) { Record-Check "I" "I.7" "tools目录合规" $script:PASS "tools存在" "卷七§7.1"
    } else { Record-Check "I" "I.7" "tools目录合规" $script:FAIL "tools不存在" "卷七§7.1" "工具链未部署" "创建tools并部署脚本" }
    # I.8 根目录散落
    $rootFiles = Safe-GetChildItem -Path $script:VAULT_ROOT -File
    $allowed = @("README.md","CHANGELOG.md","LICENSE.md","SOUL.md","AGENTS.md","HEARTBEAT.md","USER.md","TOOLS.md","KNOWLEDGE.md","IDENTITY.md","MEMORY.md")
    $strays = $rootFiles | Where-Object { $_.Name -notin $allowed }
    if ($strays.Count -eq 0) { Record-Check "I" "I.8" "根目录散落合规" $script:PASS "仅含允许文件" "卷二§2.1"
    } else { Record-Check "I" "I.8" "根目录散落合规" $script:WARN "$($strays.Count)个散落" "卷二§2.1" "未按规范归档" "迁移至对应域" }
    # I.9 raw_inbox
    $inbox = Safe-JoinPath $script:VAULT_ROOT "raw_inbox"
    $inboxEmpty = $true; $inboxItems = $null
    if (Safe-TestPath $inbox) { $inboxItems = Safe-GetChildItem -Path $inbox; $inboxEmpty = $inboxItems.Count -eq 0 }
    if ($inboxEmpty) { Record-Check "I" "I.9" "raw_inbox清空合规" $script:PASS "为空或不存在" "卷二§2.2"
    } else { Record-Check "I" "I.9" "raw_inbox清空合规" $script:WARN "$($inboxItems.Count)个文件" "卷二§2.2" "输入队列未处理" "处理或归档" }

    # ============================================================
    # II. 身份与规范层（7项）
    # ============================================================
    Write-Host "`n[II] 身份与规范层（共7项）"
    $mdFiles = Safe-GetChildItem -Path $script:VAULT_ROOT -Filter "*.md" -Recurse -File

    # II.1 YAML
    $invYaml = 0; $chkCount = 0
    foreach ($md in $mdFiles | Select-Object -First 50) {
        $chkCount++
        $c = Safe-ReadFile $md.FullName
        if ($c -and $c -match "(?s)^---\s*\n(.*?)\n---\s*\n") {
            try { $null = $Matches[1] | ConvertFrom-Yaml -ErrorAction Stop } catch { $invYaml++ }
        }
    }
    if ($invYaml -eq 0) { Record-Check "II" "II.1" "YAML格式合规" $script:PASS "抽样$($chkCount)个均合法" "卷三§3.1"
    } else { Record-Check "II" "II.1" "YAML格式合规" $script:WARN "$($invYaml)个非法" "卷三§3.1" "YAML不规范" "批量修复" }
    # II.2 ADM
    $admFiles = Safe-GetChildItem -Path (Safe-JoinPath $script:VAULT_ROOT "_approved") -Filter "*.md" -Recurse -File
    $admMiss = 0; $admChk = 0
    foreach ($bf in $admFiles | Select-Object -First 20) {
        $admChk++; $c = Safe-ReadFile $bf.FullName
        if (-not (($c -match "adm_version:") -and ($c -match "adm_owner:") -and ($c -match "adm_review_cycle:"))) { $admMiss++ }
    }
    if ($admChk -eq 0) { Record-Check "II" "II.2" "ADM三字段合规" $script:WARN "无业务文件可查" "ADM-Standard-v1.0" "业务文件未创建" "创建时强制ADM字段"
    } elseif ($admMiss -eq 0) { Record-Check "II" "II.2" "ADM三字段合规" $script:PASS "抽样$($admChk)个均含ADM" "ADM-Standard-v1.0"
    } else { Record-Check "II" "II.2" "ADM三字段合规" $script:WARN "$($admMiss)/$($admChk)缺失" "ADM-Standard-v1.0" "ADM未落地" "批量补充ADM字段" }
    # II.3 Emoji
    $emojiPat = '[\u{1F300}-\u{1F9FF}\u{2600}-\u{27BF}]'
    $emojiF = $mdFiles | Where-Object { $_.Name -match $emojiPat }
    if ($emojiF.Count -eq 0) { Record-Check "II" "II.3" "文件名无Emoji" $script:PASS "全部合规" "ADR-024"
    } else { Record-Check "II" "II.3" "文件名无Emoji" $script:FAIL "$($emojiF.Count)个含Emoji" "ADR-024" "命名不规范" "重命名+钩子禁止" }
    # II.4 WikiLink .md
    $mdSuf = 0
    foreach ($md in $mdFiles | Select-Object -First 50) {
        $c = Safe-ReadFile $md.FullName
        if ($c -and $c -match "\[\[[^]]*\.md[^]]*\]\]") { $mdSuf++ }
    }
    if ($mdSuf -eq 0) { Record-Check "II" "II.4" "禁.md后缀合规" $script:PASS "未发现" "ADR-024"
    } else { Record-Check "II" "II.4" "禁.md后缀合规" $script:WARN "$($mdSuf)个含.md" "ADR-024" "链接不规范" "批量替换" }
    # II.5 ID命名
    $idPat = '^[A-Z]{2,5}-\d{4}-\d{3}$'
    $idBad = 0; $idChk = 0
    foreach ($md in $mdFiles | Select-Object -First 30) {
        $c = Safe-ReadFile $md.FullName
        if ($c -and $c -match "(?m)^id:\s*(.+)$") { $idChk++; if ($Matches[1].Trim() -notmatch $idPat) { $idBad++ } }
    }
    if ($idChk -gt 0 -and $idBad -eq 0) { Record-Check "II" "II.5" "ID命名合规" $script:PASS "$($idChk)个均合规" "卷二§2.3"
    } else { Record-Check "II" "II.5" "ID命名合规" $script:WARN "$($idBad)/$($idChk)不合规" "卷二§2.3" "ID不规范" "批量修正" }
    # II.6 占位
    $placeholders = $mdFiles | Where-Object { (Safe-ReadFile $_.FullName) -match "status:\s*pending" }
    $invPh = 0
    foreach ($pf in $placeholders) { if ((Safe-ReadFile $pf.FullName) -notmatch "\[\[待补充\]\]") { $invPh++ } }
    if ($placeholders.Count -eq 0) { Record-Check "II" "II.6" "占位文件合规" $script:PASS "无pending文件" "Placeholder-Standard-v1.0"
    } elseif ($invPh -eq 0) { Record-Check "II" "II.6" "占位文件合规" $script:PASS "$($placeholders.Count)个均合规" "Placeholder-Standard-v1.0"
    } else { Record-Check "II" "II.6" "占位文件合规" $script:WARN "$($invPh)个不合规" "Placeholder-Standard-v1.0" "规范未落实" "补[[待补充]]标记" }
    # II.7 空文件
    $empty = $mdFiles | Where-Object { $_.Length -eq 0 }
    if ($empty.Count -eq 0) { Record-Check "II" "II.7" "无空文件合规" $script:PASS "无0字节文件" "卷二§2.3"
    } else { Record-Check "II" "II.7" "无空文件合规" $script:WARN "$($empty.Count)个空文件" "卷二§2.3" "空文件未清理" "删除或填充" }

    # ============================================================
    # III. 知识与链接层（11项）
    # ============================================================
    Write-Host "`n[III] 知识与链接层（共11项）"

    # III.1 MOC双重链接
    $invMoc = $mocData.invalid_mocs.Count
    $totMoc = $mocData.mocs_found.Count
    if ($invMoc -eq 0) { Record-Check "III" "III.1" "MOC双重链接合规" $script:PASS "$($totMoc)个MOC均合规" "卷三§3.3"
    } else { Record-Check "III" "III.1" "MOC双重链接合规" $script:WARN "$($invMoc)个缺失双重链接" "卷三§3.3" "MOC规范未落实" "补relates/relates_core" }
    # III.2 孤立节点
    $orph = $mocData.orphaned_nodes.Count
    if ($orph -le 10) { Record-Check "III" "III.2" "孤立节点合规" $script:PASS "$($orph)<=10" "卷三§3.4"
    } else { Record-Check "III" "III.2" "孤立节点合规" $script:WARN "$($orph)>10" "卷三§3.4" "未及时处理" "审查转正或删除" }
    # III.3 链接有效率
    $bc = $linkData.broken_links.Count; $vc = $linkData.valid_links
    $tl = $vc + $bc; $lr = if ($tl -gt 0) { [Math]::Round($vc/$tl*100,1) } else { 100 }
    if ($lr -ge 95) { Record-Check "III" "III.3" "链接有效率合规" $script:PASS "$($lr)>=95%" "卷三§3.1"
    } else { Record-Check "III" "III.3" "链接有效率合规" $script:WARN "$($lr)<95%" "卷三§3.1" "大量断链" "批量修复核心断链" }
    # III.4 文件夹链接清零
    if ($flc -eq 0) { Record-Check "III" "III.4" "文件夹链接清零" $script:PASS "0个" "卷三§3.2+ADR-024"
    } else { Record-Check "III" "III.4" "文件夹链接清零" $script:FAIL "$($flc)个" "卷三§3.2+ADR-024" "历史遗留" "改为指向MOC" }
    # III.5 Historical
    if ($hc -ge 48) { Record-Check "III" "III.5" "Historical豁免合规" $script:PASS "$($hc)>=48" "卷二§2.2"
    } else { Record-Check "III" "III.5" "Historical豁免合规" $script:WARN "$($hc)<48" "卷二§2.2" "归档不完整" "确认文件位置" }
    # III.6 跨域引用
    $cdl = 0
    foreach ($md in $mdFiles | Select-Object -First 50) {
        $c = Safe-ReadFile $md.FullName
        if ($c) {
            foreach ($l in [regex]::Matches($c,"\[\[([^]]+)\]\]")) {
                $t = $l.Groups[1].Value.Split("#")[0].Split("|")[0].Trim()
                if ($t -match "^[a-z]+/") { $cdl++ }
            }
        }
    }
    if ($cdl -le 5) { Record-Check "III" "III.6" "跨域引用合规" $script:PASS "$($cdl)<=5" "ADR-023"
    } else { Record-Check "III" "III.6" "跨域引用合规" $script:WARN "$($cdl)>5" "ADR-023" "耦合度高" "改为MOC间接引用" }
    # III.7 relates
    $invRel = 0
    foreach ($md in $mdFiles | Select-Object -First 30) {
        $c = Safe-ReadFile $md.FullName
        if ($c -and $c -match "(?m)^relates:\s*(.+)$") {
            $rv = $Matches[1].Trim()
            if (($rv -notmatch "^\[.*\]$") -and ($rv -ne '""') -and ($rv -ne "''") -and ($rv -notmatch "^\[")) { $invRel++ }
        }
    }
    if ($invRel -eq 0) { Record-Check "III" "III.7" "relates关系合规" $script:PASS "全部合规" "卷三§3.3"
    } else { Record-Check "III" "III.7" "relates关系合规" $script:WARN "$($invRel)个不规范" "卷三§3.3" "书写不规范" "批量修正为YAML数组" }
    # III.8 索引一致性
    $ip = Safe-JoinPath $script:REPORT_DIR "cross_index.json"
    if (Safe-TestPath $ip) {
        $idata = Get-Content $ip -Raw -Encoding UTF8 -ErrorAction SilentlyContinue | ConvertFrom-Json
        $ic = if ($idata) { $idata.PSObject.Properties.Count } else { 0 }
        $diff = [Math]::Abs($ic - $mdFiles.Count)
        if ($diff -le 10) { Record-Check "III" "III.8" "索引一致性合规" $script:PASS "误差:$diff" "卷三§3.5"
        } else { Record-Check "III" "III.8" "索引一致性合规" $script:WARN "误差:$diff" "卷三§3.5" "索引未同步" "重建索引" }
    } else { Record-Check "III" "III.8" "索引一致性合规" $script:WARN "索引文件不存在" "卷三§3.5" "未生成" "运行rebuild_cross_index.py" }
    # III.9 修剪
    if (-not (Safe-TestPath (Safe-JoinPath $script:VAULT_ROOT "_archive"))) {
        Record-Check "III" "III.9" "修剪与墓碑合规" $script:PASS "_archive已清理" "卷三§3.6"
    } else { Record-Check "III" "III.9" "修剪与墓碑合规" $script:INFO "权限受限无法详查" "卷三§3.6" }
    # III.10 隔离舱
    $isoDirs = @("vault_public","vault_bidding","vault_finance")
    $missIso = @()
    foreach ($id in $isoDirs) { if (-not (Safe-TestPath (Safe-JoinPath $script:VAULT_ROOT $id))) { $missIso += $id } }
    if ($missIso.Count -eq 0) { Record-Check "III" "III.10" "数据隔离舱合规" $script:PASS "三级齐全" "卷三§3.7"
    } else { Record-Check "III" "III.10" "数据隔离舱合规" $script:WARN "缺失:$($missIso -join ',')" "卷三§3.7" "未创建" "按白皮书创建" }
    # III.11 FAQ
    if (Safe-TestPath (Safe-JoinPath $script:VAULT_ROOT "_approved/faq")) {
        Record-Check "III" "III.11" "FAQ孵化合规" $script:PASS "FAQ目录存在" "卷三§3.8"
    } else { Record-Check "III" "III.11" "FAQ孵化合规" $script:INFO "规划中" "卷三§3.8" }

    # ============================================================
    # IV. 治理与运维层（12项）
    # ============================================================
    Write-Host "`n[IV] 治理与运维层（共12项）"

    # IV.1 ADR
    $at = $adrData.total_adrs
    if ($at -ge 22) { Record-Check "IV" "IV.1" "ADR记录完整" $script:PASS "$($at)>=22" "卷四§4.1"
    } else { Record-Check "IV" "IV.1" "ADR记录完整" $script:FAIL "$($at)<22" "卷四§4.1" "ADR不足" "补充ADR文档" }
    # IV.2 报告
    $rf = @()
    $rf += Safe-GetChildItem -Path $script:REPORT_DIR -Filter "*.json" -File
    $rf += Safe-GetChildItem -Path $script:REPORT_DIR -Filter "*.md" -File
    if ($rf.Count -ge 3) { Record-Check "IV" "IV.2" "自检报告存在" $script:PASS "$($rf.Count)个文件" "卷四§4.2"
    } else { Record-Check "IV" "IV.2" "自检报告存在" $script:WARN "$($rf.Count)个文件" "卷四§4.2" "未常态化" "建立定期生成机制" }
    # IV.3 pre-commit
    $hk = Safe-JoinPath $script:VAULT_ROOT ".git/hooks/pre-commit"
    if (Safe-TestPath $hk) { Record-Check "IV" "IV.3" "Pre-commit钩子" $script:PASS "钩子存在" "卷四§4.3"
    } else { Record-Check "IV" "IV.3" "Pre-commit钩子" $script:FAIL "钩子不存在" "卷四§4.3" "未部署" "部署pre-commit-hook.ps1" }
    # IV.4 Git提交
    $gl = git log --oneline -10 2>$null
    $pp = "^(feat|fix|docs|refactor|test|chore|style|perf)\([^)]*\):"
    $cc = $gl | Where-Object { $_ -match $pp }
    if ($cc.Count -ge 8) { Record-Check "IV" "IV.4" "Git提交规范" $script:PASS "$($cc.Count)/10合规" "卷四§4.4"
    } else { Record-Check "IV" "IV.4" "Git提交规范" $script:WARN "$($cc.Count)/10合规" "卷四§4.4" "不规范" "commit-msg钩子校验" }
    # IV.5 占位豁免
    if ($placeholders.Count -eq 0 -or $invPh -eq 0) { Record-Check "IV" "IV.5" "占位豁免合规" $script:PASS "全部合规" "Placeholder-Standard-v1.0"
    } else { Record-Check "IV" "IV.5" "占位豁免合规" $script:WARN "$($invPh)个不合规" "Placeholder-Standard-v1.0" "规范未落实" "补[[待补充]]" }
    # IV.6 HEARTBEAT
    $hbFiles = @("HEARTBEAT.md","SOUL.md") | ForEach-Object { Safe-JoinPath $script:VAULT_ROOT $_ }
    $hbExists = $hbFiles | Where-Object { Safe-TestPath $_ }
    if ($hbExists.Count -gt 0) { Record-Check "IV" "IV.6" "HEARTBEAT合规" $script:PASS "配置文件存在" "卷四§4.5"
    } else { Record-Check "IV" "IV.6" "HEARTBEAT合规" $script:WARN "配置文件不存在" "卷四§4.5" "未配置" "创建HEARTBEAT.md" }
    # IV.7 五件套
    $fp5 = @("AGENTS.md","SOUL.md","TOOLS.md","HEARTBEAT.md","KNOWLEDGE.md")
    $missFp = @()
    foreach ($fp in $fp5) { if (-not (Safe-TestPath (Safe-JoinPath $script:VAULT_ROOT $fp))) { $missFp += $fp } }
    if ($missFp.Count -eq 0) { Record-Check "IV" "IV.7" "五件套完整" $script:PASS "五件套齐全" "ADR-026"
    } else { Record-Check "IV" "IV.7" "五件套完整" $script:FAIL "缺失:$($missFp -join ',')" "ADR-026" "未创建" "补全五件套" }
    # IV.8 记忆系统
    $memF = @("MEMORY.md","DREAMS.md") | ForEach-Object { Safe-JoinPath $script:VAULT_ROOT $_ }
    $memE = $memF | Where-Object { Safe-TestPath $_ }
    if ($memE.Count -ge 2) { Record-Check "IV" "IV.8" "记忆系统合规" $script:PASS "记忆文件齐全" "卷四§4.6"
    } else { Record-Check "IV" "IV.8" "记忆系统合规" $script:WARN "存在:$($memE.Count)/2" "卷四§4.6" "未部署" "创建MEMORY.md和DREAMS.md" }
    # IV.9 记忆压缩
    if (Safe-TestPath (Safe-JoinPath $script:VAULT_ROOT "tools/memory_compress.py")) { Record-Check "IV" "IV.9" "记忆压缩合规" $script:PASS "memory_compress.py存在" "卷四§4.6"
    } else { Record-Check "IV" "IV.9" "记忆压缩合规" $script:WARN "不存在" "卷四§4.6" "未部署" "编写memory_compress.py" }
    # IV.10 梦境
    if (Safe-TestPath (Safe-JoinPath $script:VAULT_ROOT "tools/dreams_extractor.py")) { Record-Check "IV" "IV.10" "梦境提炼合规" $script:PASS "dreams_extractor.py存在" "卷四§4.7"
    } else { Record-Check "IV" "IV.10" "梦境提炼合规" $script:INFO "规划中" "卷四§4.7" }
    # IV.11 进化
    if (Safe-TestPath (Safe-JoinPath $script:VAULT_ROOT "tools/evolution_engine.py")) { Record-Check "IV" "IV.11" "进化流水线合规" $script:PASS "evolution_engine.py存在" "卷四§4.8"
    } else { Record-Check "IV" "IV.11" "进化流水线合规" $script:INFO "规划中" "卷四§4.8" }
    # IV.12 限速
    $agentsDir = Safe-JoinPath $script:VAULT_ROOT "01_winclaw_core/agents"
    $rateOk = $false
    if (Safe-TestPath $agentsDir) {
        foreach ($amd in (Safe-GetChildItem -Path $agentsDir -Filter "*.md" -Recurse -File)) {
            $c = Safe-ReadFile $amd.FullName
            if ($c -and ($c -match "rate_limit|限速|throttl")) { $rateOk = $true; break }
        }
    }
    if ($rateOk) { Record-Check "IV" "IV.12" "速度限制器合规" $script:PASS "含限速配置" "卷四§4.9"
    } else { Record-Check "IV" "IV.12" "速度限制器合规" $script:WARN "未找到限速配置" "卷四§4.9" "未配置" "添加rate_limit参数" }

    # ============================================================
    # V. 安全与信任层（13项）
    # ============================================================
    Write-Host "`n[V] 安全与信任层（共13项）"

    # V.1 红线
    $rlFile = Safe-GetChildItem -Path $script:VAULT_ROOT -Filter "*.py" -Recurse -File | Where-Object { $_.Name -match "safety|redline|immutable" } | Select-Object -First 1
    $rlFound = $false
    if ($rlFile) { $c = Safe-ReadFile $rlFile.FullName; $rlFound = ($c -match "IMMUTABLE_RULES|RED_LINES|五条红线") }
    if ($rlFound) { Record-Check "V" "V.1" "五条红线硬编码" $script:PASS "发现IMMUTABLE_RULES" "卷五§5.1"
    } else { Record-Check "V" "V.1" "五条红线硬编码" $script:FAIL "未找到" "卷五§5.1" "安全基线未编码" "硬编码IMMUTABLE_RULES" }
    # V.2
    if (Safe-TestPath (Safe-JoinPath $script:VAULT_ROOT "tools/safety_check.py")) { Record-Check "V" "V.2" "安全沙箱脚本" $script:PASS "safety_check.py存在" "卷五§5.2"
    } else { Record-Check "V" "V.2" "安全沙箱脚本" $script:FAIL "不存在" "卷五§5.2" "未部署" "编写safety_check.py" }
    # V.3
    $daemon = Safe-GetChildItem -Path $script:VAULT_ROOT -Filter "*daemon*" -Recurse -File
    if ($daemon.Count -gt 0) { Record-Check "V" "V.3" "零空窗守护" $script:PASS "守护脚本存在" "卷五§5.3"
    } else { Record-Check "V" "V.3" "零空窗守护" $script:WARN "未检测到" "卷五§5.3" "未部署" "编写守护脚本" }
    # V.4
    $hashF = Safe-GetChildItem -Path $script:VAULT_ROOT -Filter "*hash*" -Recurse -File
    if ($hashF.Count -gt 0) { Record-Check "V" "V.4" "配置哈希锁" $script:PASS "哈希锁文件存在" "卷五§5.4"
    } else { Record-Check "V" "V.4" "配置哈希锁" $script:WARN "未找到" "卷五§5.4" "未配置" "生成config_hash.lock" }
    # V.5
    if (Safe-TestPath (Safe-JoinPath $script:VAULT_ROOT "tools/injection_scanner.py")) { Record-Check "V" "V.5" "Prompt Injection防御" $script:PASS "injection_scanner.py存在" "卷五§5.5"
    } else { Record-Check "V" "V.5" "Prompt Injection防御" $script:WARN "不存在" "卷五§5.5" "未部署" "编写injection_scanner.py" }
    # V.6
    $oc = Safe-ReadFile (Safe-JoinPath $script:VAULT_ROOT "openclaw.json")
    $coolOk = $false; if ($oc) { $coolOk = ($oc -match "cooling_period") }
    if ($coolOk) { Record-Check "V" "V.6" "冷静期合规" $script:PASS "含cooling_period" "卷五§5.6"
    } else { Record-Check "V" "V.6" "冷静期合规" $script:WARN "未配置" "卷五§5.6" "未配置" "添加cooling_period>=10" }
    # V.7
    $netIso = $false; if ($oc) { $netIso = ($oc -match "127\.0\.0\.1") }
    if ($netIso) { Record-Check "V" "V.7" "网络隔离合规" $script:PASS "绑定127.0.0.1" "卷五§5.7"
    } else { Record-Check "V" "V.7" "网络隔离合规" $script:WARN "未检测127.0.0.1" "卷五§5.7" "未配置" "设置bind:127.0.0.1" }
    # V.8
    $dbl = $false; if ($oc) { $dbl = ($oc -match "allowedPaths") -and ($oc -match "deniedPaths") }
    if ($dbl) { Record-Check "V" "V.8" "围栏双锁合规" $script:PASS "allowed+denied双锁" "卷五§5.8"
    } else { Record-Check "V" "V.8" "围栏双锁合规" $script:FAIL "双锁不完整" "卷五§5.8" "未配置" "配置allowedPaths+deniedPaths" }
    # V.9
    if (Safe-TestPath (Safe-JoinPath $script:VAULT_ROOT ".env")) { Record-Check "V" "V.9" ".env文件合规" $script:PASS ".env存在" "卷五§5.9"
    } else { Record-Check "V" "V.9" ".env文件合规" $script:WARN "不存在" "卷五§5.9" "未隔离" "创建.env并加入.gitignore" }
    # V.10
    if (Safe-TestPath (Safe-JoinPath $script:VAULT_ROOT "tools/par2_check.py")) { Record-Check "V" "V.10" "Par2校验合规" $script:PASS "par2_check.py存在" "卷五§5.10"
    } else { Record-Check "V" "V.10" "Par2校验合规" $script:WARN "不存在" "卷五§5.10" "未部署" "编写par2_check.py" }
    # V.11
    $traceOk = $false; if ($oc) { $traceOk = ($oc -match "trace_id|traceId") }
    if ($traceOk) { Record-Check "V" "V.11" "Trace ID合规" $script:PASS "含trace_id" "卷五§5.11"
    } else { Record-Check "V" "V.11" "Trace ID合规" $script:WARN "未检测trace_id" "卷五§5.11" "未配置" "添加trace_id规则" }
    # V.12
    $modelOk = $false
    if ($oc) { $mm = [regex]::Matches($oc,'"provider"\s*:\s*"([^"]+)"'); $modelOk = $mm.Count -ge 4 }
    if ($modelOk) { Record-Check "V" "V.12" "四层模型路由" $script:PASS ">=4个供应商" "卷五§5.12"
    } else { Record-Check "V" "V.12" "四层模型路由" $script:WARN "供应商不足4个" "卷五§5.12" "未配置" "配置四层供应商" }
    # V.13
    if (Safe-TestPath (Safe-JoinPath $script:VAULT_ROOT "tools/cost_guard.py")) { Record-Check "V" "V.13" "平滑熔断合规" $script:PASS "cost_guard.py存在" "卷五§5.13"
    } else { Record-Check "V" "V.13" "平滑熔断合规" $script:WARN "不存在" "卷五§5.13" "未部署" "编写cost_guard.py" }

    # ============================================================
    # VI. 人机共治层（2项）
    # ============================================================
    Write-Host "`n[VI] 人机共治层（共2项）"

    # VI.1
    $hc2 = 0
    if ($gl) { $human = $gl | Where-Object { $_ -notmatch "Co-Authored|auto|bot" }; $hc2 = [Math]::Round(($human.Count/$gl.Count)*100,1) }
    if ($hc2 -ge 80) { Record-Check "VI" "VI.1" "人工确认节点" $script:PASS "人类提交$($hc2)%" "卷一§1.1"
    } else { Record-Check "VI" "VI.1" "人工确认节点" $script:WARN "人类提交$($hc2)%" "卷一§1.1" "自动化占比过高" "增加人工审核" }
    # VI.2
    $adrDir = Safe-JoinPath $script:VAULT_ROOT "_governance/ADR"
    $allAdr = Safe-GetChildItem -Path $adrDir -Filter "ADR-*.md" -File
    $threePart = $allAdr | Where-Object { $c = Safe-ReadFile $_.FullName; $c -and (($c -match "背景|决策|后果") -or ($c -match "Background|Decision|Consequences")) }
    if ($threePart.Count -ge 20) { Record-Check "VI" "VI.2" "宪法修订流程" $script:PASS "$($threePart.Count)条含三段式" "卷一§1.2"
    } else { Record-Check "VI" "VI.2" "宪法修订流程" $script:WARN "$($threePart.Count)条含三段式" "卷一§1.2" "格式不规范" "补全三段式结构" }

    # ============================================================
    # VII. 免疫与应急层（6项）
    # ============================================================
    Write-Host "`n[VII] 免疫与应急层（共6项）"

    # VII.1
    $shScripts = @("tools/selfheal_router.py","tools/shadow_switch_test.py","tools/circuit_break_test.py","tools/human_handoff_test.py","tools/disaster_recovery_test.py")
    $missSh = @()
    foreach ($s in $shScripts) { if (-not (Safe-TestPath (Safe-JoinPath $script:VAULT_ROOT $s))) { $missSh += $s } }
    if ($missSh.Count -eq 0) { Record-Check "VII" "VII.1" "L1-L4自愈脚本" $script:PASS "全部存在" "ADR-027"
    } else { Record-Check "VII" "VII.1" "L1-L4自愈脚本" $script:WARN "缺失:$($missSh -join ',')" "ADR-027" "未落地" "补全自愈脚本" }
    # VII.2
    $cgc = Safe-ReadFile (Safe-JoinPath $script:VAULT_ROOT "tools/cost_guard.py")
    $thOk = $false; if ($cgc) { $thOk = ($cgc -match "threshold|熔断|80%|95%") }
    if ($thOk) { Record-Check "VII" "VII.2" "熔断阈值配置" $script:PASS "含阈值配置" "卷五§5.4"
    } else { Record-Check "VII" "VII.2" "熔断阈值配置" $script:INFO "不存在或未配置" "卷五§5.4" }
    # VII.3~VII.6
    foreach ($entry in @(("shadow_switch_test.py","VII.3","L1影子切换"),("circuit_break_test.py","VII.4","L2熔断降级"),("human_handoff_test.py","VII.5","L3人工接管"),("disaster_recovery_test.py","VII.6","L4灾难恢复"))) {
        $f = $entry[0]; $id = $entry[1]; $desc = $entry[2]
        if (Safe-TestPath (Safe-JoinPath $script:VAULT_ROOT "tools/$f")) { Record-Check "VII" $id "$($desc)合规" $script:PASS "$f存在" "卷五§5.4"
        } else { Record-Check "VII" $id "$($desc)合规" $script:INFO "$f规划中" "卷五§5.4" }
    }

    # ============================================================
    # VIII. 演化与传承层（4项）
    # ============================================================
    Write-Host "`n[VIII] 演化与传承层（共4项）"

    # VIII.1
    $clPath = Safe-JoinPath $script:VAULT_ROOT "CHANGELOG.md"
    $clExists = Safe-TestPath $clPath
    $tags = git tag -l 2>$null
    if ($clExists -and $tags.Count -gt 0) { Record-Check "VIII" "VIII.1" "CHANGELOG对齐" $script:PASS "CHANGELOG存在 Tag数:$($tags.Count)" "卷六§6.1"
    } else { Record-Check "VIII" "VIII.1" "CHANGELOG对齐" $script:WARN "CL:$clExists Tag:$($tags.Count)" "卷六§6.1" "版本记录不完整" "补全CHANGELOG并打Tag" }
    # VIII.2
    $wpFiles = Safe-GetChildItem -Path $script:VAULT_ROOT -Filter "*.md" -File | Where-Object { $_.Name -match "白皮书|whitepaper" }
    $verCons = $true; $refV = ""
    foreach ($wf in $wpFiles | Select-Object -First 5) {
        $c = Safe-ReadFile $wf.FullName
        if ($c -and $c -match "v(\d+\.\d+)") {
            if ($refV -eq "") { $refV = $Matches[1] } elseif ($refV -ne $Matches[1]) { $verCons = $false; break }
        }
    }
    if ($verCons -and $refV -ne "") { Record-Check "VIII" "VIII.2" "白皮书版本一致" $script:PASS "统一为v$refV" "卷六§6.2"
    } else { Record-Check "VIII" "VIII.2" "白皮书版本一致" $script:WARN "不一致或无法识别" "卷六§6.2" "版本未统一" "统一为v1.6" }
    # VIII.3
    $withSrc = $allAdr | Where-Object { $c = Safe-ReadFile $_.FullName; $c -and (($c -match "设计思想|溯源|rationale") -or ($c -match "design intent")) }
    if ($withSrc.Count -ge 20) { Record-Check "VIII" "VIII.3" "设计思想溯源" $script:PASS "$($withSrc.Count)条含溯源" "卷六§6.3"
    } else { Record-Check "VIII" "VIII.3" "设计思想溯源" $script:WARN "$($withSrc.Count)条含溯源" "卷六§6.3" "缺少溯源说明" "补充设计思想段落" }
    # VIII.4
    $termF = @("_governance/terms.md","_governance/terminology.md","_approved/术语与定义.md")
    $termFound = $false
    foreach ($tf in $termF) { if (Safe-TestPath (Safe-JoinPath $script:VAULT_ROOT $tf)) { $termFound = $true; break } }
    if ($termFound) { Record-Check "VIII" "VIII.4" "术语统一表" $script:PASS "术语表存在" "ADR-029"
    } else { Record-Check "VIII" "VIII.4" "术语统一表" $script:WARN "未找到" "ADR-029" "未创建" "创建术语表" }

    # ============================================================
    # IX. 全流程闭环验证（12项）
    # ============================================================
    Write-Host "`n[IX] 全流程闭环验证（共12项）"

    # IX.1
    $tFiles = @("tools/link_validator_v2.py","tools/moc_auditor.py","tools/adr_counter.py")
    $missT = @()
    foreach ($t in $tFiles) { if (-not (Safe-TestPath (Safe-JoinPath $script:VAULT_ROOT $t))) { $missT += $t } }
    if ($missT.Count -eq 0) { Record-Check "IX" "IX.1" "配套工具链" $script:PASS "全部存在" "卷七§7.1"
    } else { Record-Check "IX" "IX.1" "配套工具链" $script:FAIL "缺失:$($missT -join ',')" "卷七§7.1" "未部署" "补全工具脚本" }
    # IX.2
    $rpts = Safe-GetChildItem -Path $script:REPORT_DIR -Filter "acceptance_report*.md" -File
    if ($rpts.Count -gt 0) { Record-Check "IX" "IX.2" "验收报告生成" $script:PASS "$($rpts.Count)份报告" "卷七§7.2"
    } else { Record-Check "IX" "IX.2" "验收报告生成" $script:WARN "未找到" "卷七§7.2" "未常态化" "建立月度验收" }
    # IX.3
    $ctDir = Safe-JoinPath $script:VAULT_ROOT "_approved/contract_mgmt"
    $ctTpl = Safe-GetChildItem -Path $ctDir -Filter "*合同*" -File
    if ($ctTpl.Count -ge 2) { Record-Check "IX" "IX.3" "合同编制链路" $script:PASS "$($ctTpl.Count)个模板" "卷七§7.3"
    } else { Record-Check "IX" "IX.3" "合同编制链路" $script:WARN "$($ctTpl.Count)个模板" "卷七§7.3" "未创建" "创建合同模板" }
    # IX.4
    if (Safe-TestPath (Safe-JoinPath $script:VAULT_ROOT "_approved/procurement/README.md")) { Record-Check "IX" "IX.4" "采购规划访问" $script:PASS "README存在" "卷七§7.4"
    } else { Record-Check "IX" "IX.4" "采购规划访问" $script:WARN "README不存在" "卷七§7.4" "未创建" "创建procurement/README.md" }
    # IX.5
    $hkWorks = $false
    if (Safe-TestPath $hk) { $hc2 = Safe-ReadFile $hk; $hkWorks = ($hc2 -match "exit 1|拒绝|reject|fail") }
    if ($hkWorks) { Record-Check "IX" "IX.5" "违规提交拦截" $script:PASS "钩子含拦截逻辑" "卷七§7.5"
    } else { Record-Check "IX" "IX.5" "违规提交拦截" $script:FAIL "钩子无拦截逻辑" "卷七§7.5" "逻辑不完整" "完善拦截规则" }
    # IX.6
    $rootMd = Safe-GetChildItem -Path $script:VAULT_ROOT -Filter "*.md" -File
    $constLinks = 0
    foreach ($rf2 in $rootMd) { $c = Safe-ReadFile $rf2.FullName; if ($c -and $c -match "\[\[_governance") { $constLinks++ } }
    if ($constLinks -ge 3) { Record-Check "IX" "IX.6" "宪法溯源性" $script:PASS "$($constLinks)个链接中枢" "卷七§7.6"
    } else { Record-Check "IX" "IX.6" "宪法溯源性" $script:WARN "$($constLinks)个链接中枢" "卷七§7.6" "未链接中枢" "添加_governance链接" }
    # IX.7
    if (Safe-TestPath (Safe-JoinPath $script:VAULT_ROOT "tools/rebuild_cross_index.py")) { Record-Check "IX" "IX.7" "索引重建验证" $script:PASS "脚本存在" "卷七§7.7"
    } else { Record-Check "IX" "IX.7" "索引重建验证" $script:WARN "不存在" "卷七§7.7" "未部署" "编写rebuild_cross_index.py" }
    # IX.8
    if (Safe-TestPath (Safe-JoinPath $script:VAULT_ROOT "tools/canary_scorer.py")) { Record-Check "IX" "IX.8" "金丝雀测试" $script:PASS "canary_scorer.py存在" "卷七§7.8"
    } else { Record-Check "IX" "IX.8" "金丝雀测试" $script:WARN "不存在" "卷七§7.8" "未部署" "编写canary_scorer.py" }
    # IX.9
    if (Safe-TestPath (Safe-JoinPath $script:VAULT_ROOT "tools/auto_fix_p0.py")) { Record-Check "IX" "IX.9" "自愈L0验证" $script:PASS "auto_fix_p0.py存在" "卷七§7.9"
    } else { Record-Check "IX" "IX.9" "自愈L0验证" $script:WARN "不存在" "卷七§7.9" "未部署" "编写auto_fix_p0.py" }
    # IX.10
    $testScripts = @("tools/shadow_switch_test.py","tools/circuit_break_test.py","tools/human_handoff_test.py","tools/disaster_recovery_test.py")
    $rt = 0
    foreach ($ts in $testScripts) { if (Safe-TestPath (Safe-JoinPath $script:VAULT_ROOT $ts)) { $rt++ } }
    if ($rt -eq 4) { Record-Check "IX" "IX.10" "L1-L4端到端" $script:PASS "4/4就绪" "卷七§7.10"
    } else { Record-Check "IX" "IX.10" "L1-L4端到端" $script:WARN "$($rt)/4就绪" "卷七§7.10" "未全部编写" "补全并演练" }
    # IX.11
    $allPy = Safe-GetChildItem -Path (Safe-JoinPath $script:VAULT_ROOT "tools") -Filter "*.py" -File
    if ($allPy.Count -ge 29) { Record-Check "IX" "IX.11" "核心脚本核查" $script:PASS "$($allPy.Count)个.py" "卷七§7.11"
    } else { Record-Check "IX" "IX.11" "核心脚本核查" $script:WARN "$($allPy.Count)<29" "卷七§7.11" "数量不足" "按清单补全" }
    # IX.12
    if (Safe-TestPath (Safe-JoinPath $script:VAULT_ROOT "tools/install.ps1")) { Record-Check "IX" "IX.12" "一键部署脚本" $script:PASS "install.ps1存在" "卷七§7.12"
    } else { Record-Check "IX" "IX.12" "一键部署脚本" $script:INFO "规划中" "卷七§7.12" }

    # ============================================================
    # 报告生成 + 最终判定
    # ============================================================
    Write-Host "`n$($script:INFO) 验收检查完成，生成汇总报告..."
    $actualTotal = $script:checkResults.Count
    $passRate = if ($actualTotal -gt 0) { [Math]::Round(($script:passCount/$actualTotal)*100,1) } else { 0 }
    $zeroItems = $script:checkResults | Where-Object { $_.Pillar -eq "ZERO" }
    $zeroPass = ($zeroItems | Where-Object { $_.Status -eq $script:FAIL }).Count -eq 0
    $overallPass = ($passRate -ge ($script:PASS_THRESHOLD*100)) -and $zeroPass

    # 生成报告
    $rl = New-Object System.Collections.Generic.List[string]
    $rl.Add("# WinClaw v1.6 知识库合规验收报告 v1.5 (Module)")
    $rl.Add("生成时间: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')")
    $rl.Add("达标判定: $(if ($overallPass) { '达标' } else { '未达标' })")
    $rl.Add("")
    $rl.Add("## 一、核心指标")
    $rl.Add("| 指标 | 数值 |")
    $rl.Add("|------|------|")
    $rl.Add("| 总检查项 | $actualTotal |")
    $rl.Add("| 通过 | $($script:passCount) |")
    $rl.Add("| 失败 | $($script:failCount) |")
    $rl.Add("| 警告 | $($script:warnCount) |")
    $rl.Add("| 信息 | $($script:infoCount) |")
    $rl.Add("| 通过率 | $passRate% |")
    $rl.Add("| P0全过 | $zeroPass |")
    $verdict = if ($overallPass) { "达标（白皮书v1.6落地生效）" } else { "未达标（需整改）" }
    $rl.Add("| 最终判定 | $verdict |")
    $rl.Add("")
    $rl.Add("## 二、P0门槛项")
    foreach ($z in $zeroItems) { $rl.Add("- [$($z.Status)] $($z.ItemId): $($z.Description) - $($z.Evidence)") }
    $rl.Add("")
    $rl.Add("## 三、详细结果")
    $rl.Add("| 支柱 | ID | 描述 | 状态 | 证据 | 白皮书 |")
    $rl.Add("|------|------|------|------|------|--------|")
    foreach ($r in $script:checkResults) { $rl.Add("| $($r.Pillar) | $($r.ItemId) | $($r.Description) | $($r.Status) | $($r.Evidence) | $($r.WhitepaperRef) |") }
    $rl.Add("")
    $rl.Add("## 四、FAIL修正闭环")
    if ($script:failItems.Count -eq 0) { $rl.Add("无FAIL项") } else {
        foreach ($f in $script:failItems) { $rl.Add("### $($f.ItemId): $($f.Description)`n- 根因: $($f.RootCause)`n- 方案: $($f.FixPlan)`n- 来源: $($f.WhitepaperRef)`n") }
    }
    $rl.Add("## 五、WARN优化建议")
    if ($script:warnItems.Count -eq 0) { $rl.Add("无WARN项") } else {
        foreach ($w in $script:warnItems) { $rl.Add("### $($w.ItemId): $($w.Description)`n- 根因: $($w.RootCause)`n- 方案: $($w.FixPlan)`n") }
    }
    $rl.Add("## 六、白皮书v1.7修订候选")
    if ($script:revisionCandidates.Count -eq 0) { $rl.Add("无候选") } else {
        foreach ($rc in $script:revisionCandidates) { $rl.Add("- $($rc.ItemId): $($rc.Description) -> $($rc.FixPlan)") }
    }

    $reportContent = $rl -join "`n"
    try {
        $reportContent | Out-File -FilePath $script:OUTPUT_REPORT -Encoding UTF8 -ErrorAction Stop
        Write-Host "$($script:INFO) 报告已保存: $($script:OUTPUT_REPORT)"
    } catch {
        Write-Host "$($script:WARN) 报告保存失败: $_"
    }

    # 控制台摘要
    Write-Host ""
    Write-Host "============================================================"
    Write-Host "$($script:INFO) 验收完成"
    Write-Host "  总检查项: $actualTotal"
    Write-Host "  通过: $($script:passCount) | 失败: $($script:failCount) | 警告: $($script:warnCount) | 信息: $($script:infoCount)"
    Write-Host "  通过率: $passRate% (达标: >=$([Math]::Round($script:PASS_THRESHOLD*100))%)"
    Write-Host "  P0全过: $zeroPass"
    $vstr = if ($overallPass) { "$($script:PASS) 达标" } else { "$($script:FAIL) 未达标" }
    Write-Host "  最终判定: $vstr"
    Write-Host "============================================================"

    # 最终判定
    if ($script:failCount -gt 0) {
        Write-Host "$($script:FAIL) 存在失败项，验收未达标" -ForegroundColor Red
        if ($PassThru) { return [PSCustomObject]@{ Success=$false; PassRate=$passRate; FailCount=$script:failCount; WarnCount=$script:warnCount; ReportPath=$script:OUTPUT_REPORT } }
        exit 1
    }
    if ($passRate -lt 80) {
        Write-Host "$($script:FAIL) 通过率低于80%" -ForegroundColor Red
        if ($PassThru) { return [PSCustomObject]@{ Success=$false; PassRate=$passRate; FailCount=$script:failCount; WarnCount=$script:warnCount; ReportPath=$script:OUTPUT_REPORT } }
        exit 1
    }
    Write-Host "$($script:PASS) 验收达标，白皮书v1.6落地生效" -ForegroundColor Green
    if ($PassThru) { return [PSCustomObject]@{ Success=$true; PassRate=$passRate; FailCount=$script:failCount; WarnCount=$script:warnCount; ReportPath=$script:OUTPUT_REPORT } }
}

function Get-WinClawReport {
    [CmdletBinding()]
    param([switch]$Latest)
    $dir = "C:\WinClaw_Vault\_metrics\reports"
    if ($Latest) {
        Get-ChildItem "$dir\acceptance_report_v15_*.md" -ErrorAction SilentlyContinue |
            Sort-Object LastWriteTime -Descending | Select-Object -First 1
    } else {
        Get-ChildItem "$dir\acceptance_report_v15_*.md" -ErrorAction SilentlyContinue
    }
}

function Get-WinClawFailItems {
    [CmdletBinding()] param()
    if (-not $script:failItems) { Write-Host "请先运行 Invoke-WinClawAcceptance" ; return }
    $script:failItems | ForEach-Object { [PSCustomObject]@{ ID=$_.ItemId; Description=$_.Description; RootCause=$_.RootCause; FixPlan=$_.FixPlan } }
}

function Get-WinClawWarnItems {
    [CmdletBinding()] param()
    if (-not $script:warnItems) { Write-Host "请先运行 Invoke-WinClawAcceptance" ; return }
    $script:warnItems | ForEach-Object { [PSCustomObject]@{ ID=$_.ItemId; Description=$_.Description; FixPlan=$_.FixPlan } }
}

function Get-WinClawRevisionCandidates {
    [CmdletBinding()] param()
    if (-not $script:revisionCandidates) { Write-Host "请先运行 Invoke-WinClawAcceptance" ; return }
    $script:revisionCandidates | ForEach-Object { [PSCustomObject]@{ ID=$_.ItemId; Description=$_.Description; Status=$_.Status; Suggestion=$_.FixPlan } }
}

# 导出
Export-ModuleMember -Function Invoke-WinClawAcceptance, Get-WinClawReport, Get-WinClawFailItems, Get-WinClawWarnItems, Get-WinClawRevisionCandidates

# 模块加载提示
Write-Host "[INFO] WinClaw.Acceptance v$script:ModuleVersion 模块已加载"
Write-Host "[INFO] 运行: Invoke-WinClawAcceptance"
Write-Host "[INFO] 查看报告: Get-WinClawReport -Latest"
