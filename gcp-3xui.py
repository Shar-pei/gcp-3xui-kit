#!/usr/bin/env python3
"""Fresh Ubuntu 22.04 amd64 GCE VM. Run via sudo python3 -I gcp-3xui.py."""
import os, sys, pwd, subprocess as sp, json, secrets, uuid, re, time, ipaddress
from pathlib import Path
from urllib.request import Request, build_opener, ProxyHandler
from urllib.error import URLError

base=Path('/root/gcp-3xui')
ui=Path('/usr/local/x-ui')
opener=build_opener(ProxyHandler({}))
def check(ok,msg):
    if not ok: sys.exit(msg)
def run(*args,**kw):
    return sp.check_output(args,text=True,**kw).strip()
def listen(port):
    return run('ss','-Hlnpt','sport = :'+str(port))
def panel():
    status=listen(2053)
    if not status or any(row.split()[3]!='127.0.0.1:2053' for row in status.splitlines()):
        sp.run(['systemctl','stop','x-ui'])
        sys.exit('面板监听异常，已请求停止服务。检查 /root/gcp-3xui/install.log')
def api(path,data=None):
    body=json.dumps(data).encode() if data else None
    req=Request(url+'panel/api/inbounds/'+path,body,headers={'Authorization':'Bearer '+token,'Content-Type':'application/json'})
    with opener.open(req,timeout=20) as f: obj=json.load(f)
    check(obj.get('success'), '3X-UI API: '+str(obj.get('msg','error')))
    return obj.get('obj')
def render(ip,c):
    s=TEMPLATE
    for k,v in [('IP',ip),('UUID',c['id']),('PUBLIC',c['pub']),('SHORT',c['sid'])]:
        check(s.count('__'+k+'__')==1,'模板异常')
        s=s.replace('__'+k+'__',v)
    return s
def inbound(c):
    client=dict(id=c['id'],email='gcp-personal',enable=True,flow='xtls-rprx-vision',
                subId=c['sub'],totalGB=0,expiryTime=0,limitIp=0)
    reality=dict(show=False,xver=0,target='www.microsoft.com:443',serverNames=['www.microsoft.com'],
                 privateKey=c['priv'],shortIds=[c['sid']],settings=dict(publicKey=c['pub'],
                 fingerprint='chrome',serverName='www.microsoft.com',spiderX='/'))
    return dict(remark='GCP-New',port=443,listen='0.0.0.0',protocol='vless',enable=True,
        total=0,expiryTime=0,settings=dict(clients=[client],decryption='none',fallbacks=[]),
        streamSettings=dict(network='tcp',security='reality',realitySettings=reality,
        tcpSettings=dict(header=dict(type='none'))),sniffing=dict(enabled=False,destOverride=['http','tls']))
def main():
    global token,url
    check(os.getuid()==0 and int(os.getenv('SUDO_UID','0'))>0,'请从普通 SSH 账号执行 sudo python3 -I gcp-3xui.py')
    user=pwd.getpwuid(int(os.environ['SUDO_UID']))
    check(os.uname().machine=='x86_64' and 'ID=ubuntu' in Path('/etc/os-release').read_text(),'仅适用于 Ubuntu amd64')
    os.umask(0o077)
    req=Request('http://169.254.169.254/computeMetadata/v1/instance/network-interfaces/0/access-configs/0/external-ip',headers={'Metadata-Flavor':'Google'})
    with opener.open(req,timeout=5) as f: ip=str(ipaddress.IPv4Address(f.read().decode().strip()))
    check(ipaddress.ip_address(ip).is_global,'需要 GCE 公网 IPv4')
    print('GCE IPv4',ip,flush=True)
    base.mkdir(mode=0o700,exist_ok=True)
    os.chdir(base)
    state=base/'state.json'
    if not state.exists():
        check(not ui.exists() and not Path('/etc/x-ui').exists() and not Path('/etc/systemd/system/x-ui.service').exists(),'发现已有安装，停止以避免覆盖。')
        print('安装依赖…',flush=True)
        sp.run(['apt-get','update'],check=True)
        sp.run(['apt-get','install','-y','curl','ca-certificates','iproute2'],check=True)
        check(not listen(443) and not listen(2053),'TCP 443 或 2053 已占用')
        sp.run(['curl','-fsSL','--retry','3','https://raw.githubusercontent.com/MHSanaei/3x-ui/master/install.sh','-o','install.sh'],check=True)
        installer=Path('install.sh').read_text()
        check(installer.count('bind_local="n"')==1 and 'XUI_PANEL_PORT' in installer and '-listenIP "127.0.0.1"' in installer,'官方安装脚本结构变动，请检查后再安装。')
        # Force the official SSH-only option in unattended mode.
        Path('install.sh').write_text(installer.replace('bind_local="n"','bind_local="y"'))
        c=dict(path=secrets.token_hex(12),username='gcp'+secrets.token_hex(5),password=secrets.token_hex(16))
        Path('panel.txt').write_text('http://127.0.0.1:2053/'+c['path']+'/\nUsername: '+c['username']+'\nPassword: '+c['password']+'\n')
        env=dict(os.environ,XUI_NONINTERACTIVE='1',XUI_PANEL_PORT='2053',XUI_SSL_MODE='none',
            XUI_WEB_BASE_PATH=c['path'],XUI_USERNAME=c['username'],XUI_PASSWORD=c['password'],XUI_SERVER_IP=ip)
        print('安装 3X-UI，详细日志仅保存在 /root/gcp-3xui/install.log',flush=True)
        with open('install.log','w') as log:
            result=sp.run(['bash','install.sh','v3.13.0'],env=env,stdout=log,stderr=sp.STDOUT,stdin=sp.DEVNULL,umask=0o022)
        check(result.returncode==0 and (ui/'x-ui').exists(),'安装失败，请检查 install.log，勿公开日志。')
        state.write_text(json.dumps(c))
    c=json.loads(state.read_text())
    os.chdir(ui)
    sp.run(['systemctl','enable','--now','x-ui'],check=True)
    for _ in range(30):
        if listen(2053): break
        time.sleep(1)
    panel()
    url='http://127.0.0.1:2053/'+c['path']+'/'
    m=re.search(r'apiToken:\s*([A-Za-z0-9._~+/=-]+)',run('./x-ui','setting','-getApiToken'))
    check(m,'未取得面板 API Token，请检查面板。')
    token=m[1]
    if 'priv' not in c:
        keys=run('./bin/xray-linux-amd64','x25519')
        pair=re.findall(r'(?m)^[^:\n]+:\s*([A-Za-z0-9_-]{43})\s*$',keys)
        check(len(pair)>=2,'Xray 密钥格式变化')
        c.update(priv=pair[0],pub=pair[1],sid=secrets.token_hex(8),id=str(uuid.uuid4()),sub=secrets.token_hex(8))
        state.write_text(json.dumps(c))
    def existing():
        return next((x for x in api('list') or [] if int(x['port'])==443),None)
    row=existing()
    if not row:
        check(not listen(443),'443 已被其他服务占用')
        api('add',inbound(c))
        row=existing()
    check(row and row['remark']=='GCP-New' and row['enable'],'面板中未找到预期的 443 入站')
    detail=api('get/'+str(row['id']))
    settings=detail['settings']
    if isinstance(settings,str): settings=json.loads(settings)
    check(any(x.get('id')==c['id'] and x.get('enable') and x.get('flow')=='xtls-rprx-vision' for x in settings['clients']),'面板客户端与本地记录不符，停止导出')
    for _ in range(30):
        if 'xray' in listen(443).lower(): break
        time.sleep(1)
    check('xray' in listen(443).lower(),'Xray 未监听 443，请检查 sudo journalctl -u x-ui -n 50')
    panel()
    out=Path(user.pw_dir)/'FlClash-GCP-New.yaml'
    data=render(ip,c)
    (base/out.name).write_text(data)
    # Drop privileges before writing into the SSH user's home.
    os.chdir('/')
    os.setgroups([])
    os.setgid(user.pw_gid)
    os.setuid(user.pw_uid)
    if out.exists() or out.is_symlink(): out=out.with_name('FlClash-GCP-New-'+secrets.token_hex(3)+'.yaml')
    with out.open('x') as f: f.write(data)
    print('面板仅监听 127.0.0.1:2053，Xray 正在监听 TCP 443。\n请用 SSH 窗口下载文件，填写完整路径：\n'+str(out))
    print('尚需在客户端验证公网连通性。查看面板登录信息：sudo cat /root/gcp-3xui/panel.txt')
TEMPLATE=r'''
# FlClash  |  Android · macOS · Windows
# 绕过大陆模式：基于 DustinWin/ruleset_geodata (mihomo-ruleset, .mrs 二进制规则集，不含去广告)。
# 国内域名/国内 IP/局域网/国内常用服务直连；GPT/Google 及其他海外服务走本文件唯一节点。
# 请在规则模式下使用，并开启 VPN 或虚拟网卡。仅供本人使用，含节点凭据。
mixed-port: 7890
allow-lan: false
mode: rule
ipv6: true
log-level: warning
unified-delay: true
find-process-mode: strict
geo-auto-update: false
tun:
  enable: true
  stack: mixed
  dns-mode: hijack
  auto-route: true
  auto-detect-interface: true
  strict-route: true
  dns-hijack:
  - any:53
  - tcp://any:53
dns:
  enable: true
  listen: 127.0.0.1:1053
  ipv6: false
  prefer-h3: false
  enhanced-mode: fake-ip
  fake-ip-range: 198.18.0.1/16
  fake-ip-filter-mode: blacklist
  fake-ip-filter:
  - localhost
  - +.localhost
  - +.lan
  - +.local
  - +.home.arpa
  - rule-set:fakeip-filter
  use-hosts: false
  use-system-hosts: false
  respect-rules: false
  default-nameserver:
  - 223.5.5.5
  - 119.29.29.29
  proxy-server-nameserver:
  - 223.5.5.5
  - 119.29.29.29
  direct-nameserver:
  - https://223.5.5.5/dns-query#DIRECT
  - https://doh.pub/dns-query#DIRECT
  nameserver:
  - https://1.1.1.1/dns-query#GCP-New
  - https://1.0.0.1/dns-query#GCP-New
  nameserver-policy:
    rule-set:private,microsoft-cn,apple-cn,google-cn,games-cn,bilibili,cn:
    - https://223.5.5.5/dns-query#DIRECT
    - https://doh.pub/dns-query#DIRECT
    +.cn:
    - https://223.5.5.5/dns-query#DIRECT
    - https://doh.pub/dns-query#DIRECT
sniffer:
  enable: true
  force-dns-mapping: true
  parse-pure-ip: true
  sniff:
    HTTP:
      ports:
      - 80
      - 8080-8880
      override-destination: true
    TLS:
      ports:
      - 443
      - 8443
      override-destination: false
    QUIC:
      ports:
      - 443
      - 8443
      override-destination: false
  skip-domain:
  - Mijia Cloud
  - +.push.apple.com
proxies:
- name: GCP-New
  type: vless
  server: '__IP__'
  port: 443
  uuid: '__UUID__'
  network: tcp
  udp: true
  tls: true
  flow: xtls-rprx-vision
  servername: www.microsoft.com
  client-fingerprint: chrome
  reality-opts:
    public-key: '__PUBLIC__'
    short-id: '__SHORT__'
    support-x25519mlkem768: true
  packet-encoding: xudp
proxy-groups:
- name: 节点选择
  type: select
  proxies:
  - GCP-New
- name: AI 平台
  type: select
  proxies:
  - 节点选择
  - DIRECT
- name: 油管视频
  type: select
  proxies:
  - 节点选择
  - DIRECT
- name: 电报消息
  type: select
  proxies:
  - 节点选择
  - DIRECT
- name: 国外媒体
  type: select
  proxies:
  - 节点选择
  - DIRECT
- name: 游戏平台
  type: select
  proxies:
  - 节点选择
  - DIRECT
- name: 网络测试
  type: select
  proxies:
  - DIRECT
  - 节点选择
- name: 微软国内
  type: select
  proxies:
  - DIRECT
  - 节点选择
- name: 苹果国内
  type: select
  proxies:
  - DIRECT
  - 节点选择
- name: 谷歌国内
  type: select
  proxies:
  - DIRECT
  - 节点选择
- name: 游戏国内
  type: select
  proxies:
  - DIRECT
  - 节点选择
- name: 哔哩哔哩
  type: select
  proxies:
  - DIRECT
  - 节点选择
- name: 国内域名
  type: select
  proxies:
  - DIRECT
  - 节点选择
- name: 国内 IP
  type: select
  proxies:
  - DIRECT
  - 节点选择
rule-providers:
  fakeip-filter:
    type: http
    behavior: domain
    format: mrs
    path: ./ruleset/fakeip-filter.mrs
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/fakeip-filter.mrs
    proxy: 节点选择
    interval: 86400
  private:
    type: http
    behavior: domain
    format: mrs
    path: ./ruleset/private.mrs
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/private.mrs
    proxy: 节点选择
    interval: 86400
  applications:
    type: http
    behavior: classical
    format: text
    path: ./ruleset/applications.list
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/applications.list
    proxy: 节点选择
    interval: 86400
  microsoft-cn:
    type: http
    behavior: domain
    format: mrs
    path: ./ruleset/microsoft-cn.mrs
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/microsoft-cn.mrs
    proxy: 节点选择
    interval: 86400
  apple-cn:
    type: http
    behavior: domain
    format: mrs
    path: ./ruleset/apple-cn.mrs
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/apple-cn.mrs
    proxy: 节点选择
    interval: 86400
  google-cn:
    type: http
    behavior: domain
    format: mrs
    path: ./ruleset/google-cn.mrs
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/google-cn.mrs
    proxy: 节点选择
    interval: 86400
  games-cn:
    type: http
    behavior: domain
    format: mrs
    path: ./ruleset/games-cn.mrs
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/games-cn.mrs
    proxy: 节点选择
    interval: 86400
  games:
    type: http
    behavior: domain
    format: mrs
    path: ./ruleset/games.mrs
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/games.mrs
    proxy: 节点选择
    interval: 86400
  netflix:
    type: http
    behavior: domain
    format: mrs
    path: ./ruleset/netflix.mrs
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/netflix.mrs
    proxy: 节点选择
    interval: 86400
  disney:
    type: http
    behavior: domain
    format: mrs
    path: ./ruleset/disney.mrs
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/disney.mrs
    proxy: 节点选择
    interval: 86400
  max:
    type: http
    behavior: domain
    format: mrs
    path: ./ruleset/max.mrs
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/max.mrs
    proxy: 节点选择
    interval: 86400
  primevideo:
    type: http
    behavior: domain
    format: mrs
    path: ./ruleset/primevideo.mrs
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/primevideo.mrs
    proxy: 节点选择
    interval: 86400
  appletv:
    type: http
    behavior: domain
    format: mrs
    path: ./ruleset/appletv.mrs
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/appletv.mrs
    proxy: 节点选择
    interval: 86400
  youtube:
    type: http
    behavior: domain
    format: mrs
    path: ./ruleset/youtube.mrs
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/youtube.mrs
    proxy: 节点选择
    interval: 86400
  tiktok:
    type: http
    behavior: domain
    format: mrs
    path: ./ruleset/tiktok.mrs
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/tiktok.mrs
    proxy: 节点选择
    interval: 86400
  bilibili:
    type: http
    behavior: domain
    format: mrs
    path: ./ruleset/bilibili.mrs
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/bilibili.mrs
    proxy: 节点选择
    interval: 86400
  spotify:
    type: http
    behavior: domain
    format: mrs
    path: ./ruleset/spotify.mrs
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/spotify.mrs
    proxy: 节点选择
    interval: 86400
  media:
    type: http
    behavior: domain
    format: mrs
    path: ./ruleset/media.mrs
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/media.mrs
    proxy: 节点选择
    interval: 86400
  ai:
    type: http
    behavior: domain
    format: mrs
    path: ./ruleset/ai.mrs
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/ai.mrs
    proxy: 节点选择
    interval: 86400
  networktest:
    type: http
    behavior: domain
    format: mrs
    path: ./ruleset/networktest.mrs
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/networktest.mrs
    proxy: 节点选择
    interval: 86400
  tld-proxy:
    type: http
    behavior: domain
    format: mrs
    path: ./ruleset/tld-proxy.mrs
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/tld-proxy.mrs
    proxy: 节点选择
    interval: 86400
  gfw:
    type: http
    behavior: domain
    format: mrs
    path: ./ruleset/gfw.mrs
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/gfw.mrs
    proxy: 节点选择
    interval: 86400
  proxy:
    type: http
    behavior: domain
    format: mrs
    path: ./ruleset/proxy.mrs
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/proxy.mrs
    proxy: 节点选择
    interval: 86400
  cn:
    type: http
    behavior: domain
    format: mrs
    path: ./ruleset/cn.mrs
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/cn.mrs
    proxy: 节点选择
    interval: 86400
  privateip:
    type: http
    behavior: ipcidr
    format: mrs
    path: ./ruleset/privateip.mrs
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/privateip.mrs
    proxy: 节点选择
    interval: 86400
  cnip:
    type: http
    behavior: ipcidr
    format: mrs
    path: ./ruleset/cnip.mrs
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/cnip.mrs
    proxy: 节点选择
    interval: 86400
  telegramip:
    type: http
    behavior: ipcidr
    format: mrs
    path: ./ruleset/telegramip.mrs
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/telegramip.mrs
    proxy: 节点选择
    interval: 86400
  netflixip:
    type: http
    behavior: ipcidr
    format: mrs
    path: ./ruleset/netflixip.mrs
    url: https://github.com/DustinWin/ruleset_geodata/releases/download/mihomo-ruleset/netflixip.mrs
    proxy: 节点选择
    interval: 86400
rules:
- RULE-SET,private,DIRECT
- RULE-SET,applications,DIRECT
- RULE-SET,microsoft-cn,微软国内
- RULE-SET,apple-cn,苹果国内
- RULE-SET,google-cn,谷歌国内
- RULE-SET,games-cn,游戏国内
- RULE-SET,games,游戏平台
- RULE-SET,netflix,国外媒体
- RULE-SET,disney,国外媒体
- RULE-SET,max,国外媒体
- RULE-SET,primevideo,国外媒体
- RULE-SET,appletv,国外媒体
- RULE-SET,youtube,油管视频
- RULE-SET,tiktok,国外媒体
- RULE-SET,bilibili,哔哩哔哩
- RULE-SET,spotify,国外媒体
- RULE-SET,media,国外媒体
- RULE-SET,ai,AI 平台
- RULE-SET,networktest,网络测试
- RULE-SET,tld-proxy,节点选择
- RULE-SET,gfw,节点选择
- RULE-SET,proxy,节点选择
- RULE-SET,cn,国内域名
- RULE-SET,privateip,DIRECT,no-resolve
- RULE-SET,cnip,国内 IP
- RULE-SET,telegramip,电报消息,no-resolve
- RULE-SET,netflixip,国外媒体,no-resolve
- MATCH,节点选择
'''
if __name__=='__main__': main()
