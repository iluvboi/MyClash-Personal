#!/usr/bin/env python3
"""Generate the personal Mihomo script from the latest AIsouler/MyClash upstream."""
from __future__ import annotations

import re
import subprocess
import urllib.request
from pathlib import Path

UPSTREAM_RAW = "https://raw.githubusercontent.com/AIsouler/MyClash/main/Script/mihomoScript.js"
OUTPUT = Path("mihomoScript.js")
SHA_FILE = Path("upstream.sha")

# Only additions to upstream nodeGroupConfigs, plus Taiwan's flag/icon.
ADDITIONAL_REGIONS = r"""
  {
    name: '韩国',
    type: 'region',
    flag: '🇰🇷',
    regex: /🇰🇷|(?<!北)(?:韩国|南韩)|首尔|汉城|仁川|春川|釜山|大邱|大田|光州|济州|(?<![A-Za-z])(?:KR|KOR|ICN|(?<!North\s*)(?<!NORTH\s*)(?:[Kk]orea|KOREA)(?:n|N)?|[Ss]eoul|SEOUL|[Ii]ncheon|INCHEON|[Cc]huncheon|CHUNCHEON|[Bb]usan|BUSAN|[Pp]usan|PUSAN|[Jj]eju|JEJU)(?![A-Za-z])/,
    icon: 'https://cdn.jsdelivr.net/gh/appshubcc/Qure_Style_SVG@main/icon/svg/flag/South_Korea.svg',
  },
  {
    name: '加拿大',
    type: 'region',
    flag: '🇨🇦',
    regex: /🇨🇦|加拿大|多伦多|温哥华|蒙特利尔|渥太华|卡尔加里|(?<![A-Za-z])(?:CA|CAN)(?![A-Za-z])|canada/i,
    icon: 'https://cdn.jsdelivr.net/gh/appshubcc/Qure_Style_SVG@main/icon/svg/flag/Canada.svg',
  },
  {
    name: '印度',
    type: 'region',
    flag: '🇮🇳',
    regex: /🇮🇳|印度|孟买|新德里|德里|班加罗尔|金奈|海得拉巴|(?<![A-Za-z])IND(?![A-Za-z])|india/i,
    icon: 'https://cdn.jsdelivr.net/gh/appshubcc/Qure_Style_SVG@main/icon/svg/flag/India.svg',
  },
  {
    name: '德国',
    type: 'region',
    flag: '🇩🇪',
    regex: /🇩🇪|德国|柏林|法兰克福|慕尼黑|汉堡|杜塞尔多夫|(?<![A-Za-z])(?:DE|DEU|GER)(?![A-Za-z])|germany/i,
    icon: 'https://cdn.jsdelivr.net/gh/appshubcc/Qure_Style_SVG@main/icon/svg/flag/Germany.svg',
  },
  {
    name: '法国',
    type: 'region',
    flag: '🇫🇷',
    regex: /🇫🇷|法国|巴黎|马赛|里昂|(?<![A-Za-z])(?:FR|FRA)(?![A-Za-z])|france/i,
    icon: 'https://cdn.jsdelivr.net/gh/appshubcc/Qure_Style_SVG@main/icon/svg/flag/France.svg',
  },
  {
    name: '澳大利亚',
    type: 'region',
    flag: '🇦🇺',
    regex: /🇦🇺|澳大利亚|澳洲|悉尼|墨尔本|布里斯班|珀斯|阿德莱德|(?<![A-Za-z])(?:AU|AUS)(?![A-Za-z])|australia/i,
    icon: 'https://cdn.jsdelivr.net/gh/appshubcc/Qure_Style_SVG@main/icon/svg/flag/Australia.svg',
  },
  {
    name: '英国',
    type: 'region',
    flag: '🇬🇧',
    regex: /🇬🇧|英国|伦敦|曼彻斯特|伯明翰|格拉斯哥|爱丁堡|(?<![A-Za-z])(?:UK|GB|GBR)(?![A-Za-z])|united\s*kingdom|great\s*britain|britain|england/i,
    icon: 'https://cdn.jsdelivr.net/gh/appshubcc/Qure_Style_SVG@main/icon/svg/flag/United_Kingdom.svg',
  },
  {
    name: 'VIP香港',
    type: 'region',
    flag: '🇭🇰',
    regex: /^(?=.*(?<![A-Za-z])VIP(?![A-Za-z]))(?!.*(?:🇺🇸|美国|洛杉矶|纽约|旧金山|西雅图|芝加哥|达拉斯|(?<![A-Za-z])(?:US|USA)(?![A-Za-z])|united\s*states|america))/i,
    icon: 'https://cdn.jsdelivr.net/gh/appshubcc/Qure_Style_SVG@main/icon/svg/flag/Hong_Kong.svg',
  },
  {
    name: 'VIP美国',
    type: 'region',
    flag: '🇺🇸',
    regex: /^(?=.*(?<![A-Za-z])VIP(?![A-Za-z]))(?=.*(?:🇺🇸|美国|洛杉矶|纽约|旧金山|西雅图|芝加哥|达拉斯|(?<![A-Za-z])(?:US|USA)(?![A-Za-z])|united\s*states|america))/i,
    icon: 'https://cdn.jsdelivr.net/gh/appshubcc/Qure_Style_SVG@main/icon/svg/flag/United_States.svg',
  },
"""
def get_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "MyClash-Personal-Sync"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return response.read().decode("utf-8")

def patch_regions(source: str) -> str:
    """Apply Taiwan styling and add only personal regions missing from upstream."""
    pattern = re.compile(
        r"(const\s+nodeGroupConfigs\s*=\s*\[)(.*?)(\n\];)",
        re.S,
    )
    matches = list(pattern.finditer(source))
    if len(matches) != 1:
        raise RuntimeError(f"Expected one upstream nodeGroupConfigs block, found {len(matches)}; refusing to publish.")

    block = matches[0].group(2)
    taiwan_pattern = re.compile(
        r"(\{\s*name:\s*'台湾',.*?flag:\s*)'🇹🇼'(,\s*regex:.*?icon:\s*)`\$\{iconBaseUrl\}Taiwan\.svg`(,\s*\})",
        re.S,
    )
    custom_taiwan_icon = "https://cdn.jsdelivr.net/gh/appshubcc/Qure_Style_SVG@main/icon/svg/common/AsiaMap.svg"
    if custom_taiwan_icon not in block:
        block, count = taiwan_pattern.subn(
            lambda m: m.group(1) + "'🏝️'" + m.group(2) + "'" + custom_taiwan_icon + "'" + m.group(3),
            block,
        )
        if count != 1:
            raise RuntimeError(f"Expected exactly one Taiwan entry to customize, found {count}; refusing to publish.")
    else:
        taiwan_entries = re.findall(r"name:\s*'台湾'", block)
        if len(taiwan_entries) != 1:
            raise RuntimeError(f"Expected exactly one Taiwan entry, found {len(taiwan_entries)}; refusing to publish.")

    # Preserve definitions already adopted by upstream; append only missing names.
    existing_names = re.findall(r"name:\s*'([^']+)'", block)
    if len(existing_names) != len(set(existing_names)):
        raise RuntimeError("Duplicate region names already exist upstream; refusing to publish.")

    additions = []
    for entry in re.split(r"(?=^  \{)", ADDITIONAL_REGIONS.strip(), flags=re.M):
        entry = entry.strip()
        if not entry:
            continue
        name_match = re.search(r"name:\s*'([^']+)'", entry)
        if not name_match:
            raise RuntimeError("Could not identify a personal region name; refusing to publish.")
        name = name_match.group(1)
        entry = re.sub(r",\s*$", "", entry)
        if name not in existing_names:
            additions.append("  " + entry.lstrip())
            existing_names.append(name)

    updated_block = block.rstrip()
    if additions:
        updated_block += "\n" + ",\n".join(additions)
    source = source[:matches[0].start()] + matches[0].group(1) + updated_block + matches[0].group(3) + source[matches[0].end():]

    # Upstream now treats a region with no ruleOptionsEnable entry as disabled
    # (previously default-on), so personal regions need explicit entries or
    # their groups silently disappear. Korea keeps its upstream false.
    # Upstream has since adopted some personal regions with their own
    # `name: false` entries after the Korea line; inserting a second
    # `name: true` before them would be overridden by the later false
    # (duplicate object keys), silently dropping those groups. So flip
    # adopted entries in place and only insert the ones upstream lacks.
    options_anchor = "  韩国: false, // 韩国节点策略组\n"
    if source.count(options_anchor) != 1:
        raise RuntimeError("Expected exactly one Korea option entry; refusing to publish.")
    insertions = []
    for name in ("加拿大", "印度", "德国", "法国", "澳大利亚", "英国", "VIP香港", "VIP美国"):
        upstream_off = f"  {name}: false, // {name}节点策略组\n"
        upstream_on = f"  {name}: true, // {name}节点策略组\n"
        personal_on = f"  {name}: true, // {name}节点策略组（个人添加）\n"
        if source.count(upstream_off) == 1:
            source = source.replace(upstream_off, upstream_on, 1)
        elif source.count(upstream_on) == 1 or source.count(personal_on) == 1:
            continue  # Already enabled (upstream default or previously patched).
        elif upstream_off in source or upstream_on in source or personal_on in source:
            raise RuntimeError(f"Expected at most one option entry for {name}; refusing to publish.")
        else:
            insertions.append(personal_on)
    if insertions:
        source = source.replace(options_anchor, options_anchor + "".join(insertions), 1)
    return source


def patch_adblock(source: str) -> str:
    """Add the 217heidai rule 10 MRS provider and enable AdBlock in minimal mode."""
    # Upstream cb0c17b factorized functional groups; AdBlock is now a
    # createFunctionalGroupConfig call. Expand it back to the native object
    # (with the fields the factory would generate) so the published script
    # keeps the exact previous AdBlock shape plus the personal providers.
    old_service = """  createFunctionalGroupConfig('AdBlock', {
    ruleSetName: 'category-ads',
    icon: 'AdBlock',
    reject: true,
    priority: true,
  }),"""
    new_service = """  {
    name: 'AdBlock',
    baseOption: selectBaseOption,
    reject: true,
    priority: true,
    providers: {
      'category-ads': {
        ...domainRuleProviderBase,
        url: `${ruleSetBaseUrl}geosite/category-ads.mrs`,
        path: './ruleset/category-ads.mrs',
        'path-in-bundle': 'geo/geosite/category-ads.mrs',
      },
      adblockmihomo: {
        ...domainRuleProviderBase,
        interval: 28800,
        url: 'https://raw.githubusercontent.com/217heidai/adblockfilters/dist/adblockmihomo.mrs',
        path: './ruleset/adblockmihomo.mrs',
      },
    },
    icon: `${iconBaseUrl}AdBlock.svg`,
    rules: [
      // 京东详情页接口域名被广告名单误杀，先直连放行京东主域与图片域
      'DOMAIN-SUFFIX,jd.com,DIRECT',
      'DOMAIN-SUFFIX,360buyimg.com,DIRECT',
      'RULE-SET,category-ads,AdBlock',
      'RULE-SET,adblockmihomo,AdBlock',
    ],
  },"""
    if source.count(old_service) != 1:
        raise RuntimeError("Expected exactly one unchanged upstream AdBlock service block; refusing to publish.")
    source = source.replace(old_service, new_service, 1)

    old_minimal = """function buildMinimalFunctionalGroups(allProxyNames, customNodeGroupNames, chainGroup) {
  const autoSelectGroupEnabled = ruleOptionsEnable.自动选择;
"""
    new_minimal = """function buildMinimalFunctionalGroups(allProxyNames, customNodeGroupNames, chainGroup) {
  const autoSelectGroupEnabled = ruleOptionsEnable.自动选择;
  const adBlockService = serviceConfigs.find((svc) => svc.name === 'AdBlock');
  const adBlockEnabled = Boolean(ruleOptionsEnable.AdBlock && adBlockService);
  const adBlockGroup = adBlockEnabled
    ? {
        ...selectBaseOption,
        name: adBlockService.name,
        proxies: ['REJECT', 'REJECT-DROP', 'PASS'],
        icon: adBlockService.icon,
      }
    : null;
  const finalRuleProviders = { ...baseRuleProviders };
  if (adBlockEnabled) {
    Object.assign(finalRuleProviders, adBlockService.providers || {});
  }
"""
    if source.count(old_minimal) != 1:
        raise RuntimeError("Expected exactly one minimal-mode provider initialization; refusing to publish.")
    source = source.replace(old_minimal, new_minimal, 1)

    old_return = """    functionalGroups: [defaultGroup, ...(autoSelectGroupEnabled ? [autoSelectGroup] : [])],
    functionalRules: [],
    functionalIpRules: [],
    priorityRules: [],
    finalRuleProviders: { ...baseRuleProviders },"""
    new_return = """    functionalGroups: [
      defaultGroup,
      ...(autoSelectGroupEnabled ? [autoSelectGroup] : []),
      ...(adBlockGroup ? [adBlockGroup] : []),
    ],
    functionalRules: [],
    functionalIpRules: [],
    priorityRules: adBlockEnabled ? [...(adBlockService.priority ? adBlockService.rules || [] : [])] : [],
    finalRuleProviders,"""
    if source.count(old_return) != 1:
        raise RuntimeError("Expected exactly one minimal-mode return block; refusing to publish.")
    source = source.replace(old_return, new_return, 1)
    return source


def patch_lol_direct_rules(source: str) -> str:
    """Put LOL process direct rules ahead of every other generated rule.

    Game traffic must bypass the proxy entirely (TUN mode would otherwise
    route it through a node and inflate ping), so these sit before
    priorityRules, which is where the AdBlock/JD-whitelist rules live.
    """
    old_rules = """  newConfig['rules'] = [
    ...priorityRules,"""
    new_rules = """  newConfig['rules'] = [
    // LOL 游戏进程直连：TUN 下不走节点，避免 ping 被代理拉高
    'PROCESS-NAME,League of Legends.exe,DIRECT',
    'PROCESS-NAME,LeagueClient.exe,DIRECT',
    'PROCESS-NAME,LeagueClientUx.exe,DIRECT',
    'PROCESS-NAME,RiotClientServices.exe,DIRECT',
    ...priorityRules,"""
    if source.count(old_rules) != 1:
        raise RuntimeError("Expected exactly one main() rules assembly anchor; refusing to publish.")
    return source.replace(old_rules, new_rules, 1)


def patch_allow_lan(source: str) -> str:
    """Keep allow-lan=true (personal choice; upstream now defaults to false).

    Only affects other LAN devices using this client as a proxy; local TUN
    use is unaffected. Fail closed if the anchor disappears (upstream rename).
    """
    if source.count("newConfig['allow-lan'] = false;") == 1:
        return source.replace("newConfig['allow-lan'] = false;", "newConfig['allow-lan'] = true;", 1)
    if source.count("newConfig['allow-lan'] = true;") == 1:
        return source
    raise RuntimeError("Expected exactly one upstream allow-lan assignment; refusing to publish.")


def audit_generated(upstream: str, generated: str) -> None:
    """Fail closed unless the output is byte-for-byte the approved patch of upstream."""
    expected = patch_allow_lan(patch_lol_direct_rules(patch_adblock(patch_regions(upstream))))
    if generated != expected:
        raise RuntimeError("Generated script contains changes outside the approved region, AdBlock, LOL direct-rule, and allow-lan patches.")

def main() -> None:
    upstream = get_text(UPSTREAM_RAW)
    result = subprocess.run(
        ["git", "ls-remote", "https://github.com/AIsouler/MyClash.git", "refs/heads/main"],
        check=True, capture_output=True, text=True, timeout=60,
    )
    commit_sha = result.stdout.split()[0] if result.stdout.split() else None
    if not isinstance(commit_sha, str) or len(commit_sha) != 40:
        raise RuntimeError("Could not identify upstream main commit SHA via git ls-remote.")
    generated = patch_allow_lan(patch_lol_direct_rules(patch_adblock(patch_regions(upstream))))
    audit_generated(upstream, generated)
    OUTPUT.write_text(generated, encoding="utf-8")
    SHA_FILE.write_text(commit_sha + "\n", encoding="utf-8")
    print(f"Generated {OUTPUT} from AIsouler/MyClash commit {commit_sha}")

if __name__ == "__main__":
    main()
