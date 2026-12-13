from __future__ import annotations
import os,pathlib,pty,select,subprocess,threading,time,re,signal,json,sys,xml.etree.ElementTree as ET
server=pathlib.Path(sys.argv[1]).resolve(); base=pathlib.Path(__file__).resolve().parents[1]; probe=server/'LocalMods'/'QYZ_OMEGA_R52_MINIMAL_DENSE_COMBINED'; out=base/'evidence'/'cloud'/'r52_minimal_dense_runtime'; out.mkdir(parents=True,exist_ok=True); sv=server
for n in ('RESULT.txt','boot.txt','roundstart.txt'):
    try:(probe/n).unlink()
    except FileNotFoundError:pass
root=ET.Element('config',{'version':'1.15.38.1','language':'Simplified Chinese','verboselogging':'false','savedebugconsolelogs':'true','autoordermodlist':'false'})
cps=ET.SubElement(root,'contentpackages');ET.SubElement(cps,'corepackage',{'path':'Content/ContentPackages/Vanilla.xml'});regs=ET.SubElement(cps,'regularpackages')
for x in ['LocalMods/Home & Harbor/filelist.xml','LocalMods/LuaCsForBarotrauma/filelist.xml','LocalMods/QYZ_OMEGA_R52_MINIMAL_DENSE_COMBINED/filelist.xml']:ET.SubElement(regs,'package',{'path':x,'enabled':'true'})
t=ET.ElementTree(root);ET.indent(t,space='  ');t.write(sv/'config_player.xml',encoding='utf-8',xml_declaration=True)
(sv/'serversettings.xml').write_text('<?xml version="1.0" encoding="utf-8"?>\n<serversettings ServerName="R52 MINIMAL DENSE z3-z4 trace" name="R52 MINIMAL DENSE z3-z4 trace" IsPublic="False" password="" port="28997" queryport="28998" enableupnp="false" RequireAuthentication="False" StartWhenClientsReady="False" MaxPlayers="4" AutoRestart="False" TickRate="30" BotCount="3" MaxBotCount="3" SelectedSubmarine="乾元·极 [R52 MINIMAL DENSE]" Language="Chinese" />\n',encoding='utf-8')
m,s=pty.openpty();p=subprocess.Popen([str(sv/'DedicatedServer')],cwd=sv,stdin=s,stdout=s,stderr=s,close_fds=True,start_new_session=True);os.close(s);buf=[];stop=False
def rd():
    while not stop:
        try:
            r,_,_=select.select([m],[],[],.2)
            if r:
                d=os.read(m,65536)
                if not d:break
                buf.append(d)
                for _ in range(d.count(b'\x1b[6n')):
                    try:os.write(m,b'\x1b[1;1R')
                    except:break
            if p.poll() is not None:break
        except:break
threading.Thread(target=rd,daemon=True).start()
def txt():return b''.join(buf).decode('utf8','replace')
def wait(rx,sec,start=0):
    end=time.time()+sec
    while time.time()<end:
        if re.search(rx,txt()[start:],re.I):return True
        if p.poll() is not None:break
        time.sleep(.2)
    return False
def send(x,d=.7):
    try:os.write(m,(x+'\n').encode())
    except:pass
    time.sleep(d)
report={}
try:
    report['server_started']=wait('Server started',75);print('SERVER',report['server_started'],flush=True)
    if not report['server_started']: raise RuntimeError('server not started')
    send('sub "乾元·极 [R52 MINIMAL DENSE]"');send('gamemode 0');send('botcount 3');send('start')
    end=time.time()+60
    while time.time()<end and not (probe/'roundstart.txt').exists():time.sleep(.2)
    report['roundstart']=(probe/'roundstart.txt').exists();print('ROUNDSTART',report['roundstart'],flush=True)
    if not report['roundstart']: raise RuntimeError('roundStart not observed')
    last='';deadline=time.time()+140
    while time.time()<deadline and p.poll() is None:
        try:
            s=(probe/'RESULT.txt').read_text(errors='replace')
            if s!=last:
                keep=[ln for ln in s.splitlines() if re.match(r'^(chosen|suit|oxygen|error|force_ok|force_ret|initial_damage|initial_leak|t(1|2|3|4|5|6|8|10|12|15|20|30|40|50)_(room|current|active|node|next|node_hull|next_hull|damage|leak)|reached_z4|repaired|elapsed|final_damage|final_leak|PASS|driver_exception)',ln,re.I)]
                print('PROGRESS',' | '.join(keep[-30:]),flush=True);last=s
            if re.search(r'^PASS=',s,re.M):break
        except FileNotFoundError:pass
        time.sleep(.5)
    try:result=(probe/'RESULT.txt').read_text(errors='replace')
    except:result=''
    report['result']=result
except Exception as e:
    report['runner_exception']=repr(e)
finally:
    stop=True
    try:os.killpg(p.pid,signal.SIGKILL)
    except:pass
    try:p.wait(timeout=4)
    except:pass
    try:os.close(m)
    except:pass
clean=re.sub(r'\x1b\[[0-9;?]*[A-Za-z]','',txt())
(out/'SERVER.log').write_text(clean)
(out/'RESULT.txt').write_text(report.get('result',''))
report['dlc_loaded']='[HomeAndHarborServer] DLC loaded' in clean
report['material_errors']=[ln for ln in clean.splitlines() if re.search(r'Unhandled Exception|Fatal Error|failed to load content|could not load content|MoonSharp.*Exception|not found.*prefab|prefab.*not found',ln,re.I)]
report['dynamic_pass']=('PASS=true' in report.get('result','')) and report.get('server_started') and report.get('roundstart') and report['dlc_loaded'] and not report['material_errors']
(out/'RESULT.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('FINAL_RESULT_PATH',out/'RESULT.txt',flush=True)
