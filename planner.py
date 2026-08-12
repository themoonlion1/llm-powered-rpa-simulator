import json,re,requests
from config import OLLAMA_URL,OLLAMA_MODEL,OLLAMA_TIMEOUT

SYSTEM='''You are an RPA planner for a safe virtual desktop. Return ONLY a JSON array. Allowed actions: open, click_button, type, wait, read_display, create_file, create_folder, delete_selected, restore_selected, empty_trash, open_folder, go_up. Apps: calculator, notepad, file manager, trash. Button labels: 0-9,+,-,*,/,=,C. File actions operate only on the virtual filesystem. Preserve user names exactly. No markdown.'''


def _deterministic(command):
    s=command.lower()
    m=re.search(r'(?:add|calculate|sum of)\s+(-?\d+(?:\.\d+)?)\s*(?:and|\+)\s*(-?\d+(?:\.\d+)?)',s) or re.search(r'(-?\d+(?:\.\d+)?)\s*\+\s*(-?\d+(?:\.\d+)?)',s)
    if m:
        a,b=m.group(1),m.group(2);plan=[{'action':'open','app':'calculator'}]
        for ch in a: plan.append({'action':'click_button','label':'-' if ch=='-' else ch})
        plan.append({'action':'click_button','label':'+'})
        for ch in b: plan.append({'action':'click_button','label':ch})
        plan += [{'action':'click_button','label':'='},{'action':'read_display','app':'calculator'}]
        if 'notepad' in s or 'write' in s or 'put the answer' in s: plan += [{'action':'open','app':'notepad'},{'action':'type','text':'Result is {display_text}'}]
        return plan

    if re.search(r'\b(open|launch)\b.*\b(file manager|files)\b',s): return [{'action':'open','app':'file manager'}]
    if re.search(r'\b(open|launch)\b.*\btrash\b',s): return [{'action':'open','app':'trash'}]
    if 'create' in s and 'folder' in s:
        name=re.search(r'(?:folder)\s+(?:called|named)?\s*["\']?([\w .-]+)["\']?$',command,re.I)
        return [{'action':'open','app':'file manager'},{'action':'create_folder','name':name.group(1).strip() if name else 'New Folder'}]
    if 'create' in s and ('file' in s or 'document' in s):
        name=re.search(r'(?:file|document)\s+(?:called|named)?\s*["\']?([\w .-]+)["\']?$',command,re.I)
        return [{'action':'open','app':'file manager'},{'action':'create_file','name':name.group(1).strip() if name else 'New File.txt'}]
    if 'empty' in s and 'trash' in s: return [{'action':'open','app':'trash'},{'action':'empty_trash'}]
    return None


def _clean(raw):
    raw=raw.strip();raw=re.sub(r'^```(?:json)?\s*|\s*```$','',raw,flags=re.I);raw=raw.replace('"label": "=""','"label": "="').replace('"label":"=""','"label":"="')
    try:v=json.loads(raw)
    except json.JSONDecodeError:
        dec=json.JSONDecoder();v=None
        for m in re.finditer(r'[\[]',raw):
            try:v,_=dec.raw_decode(raw[m.start():]);break
            except json.JSONDecodeError:continue
        if v is None:return None
    if isinstance(v,dict):v=v.get('actions') or v.get('plan') or v.get('steps') or [v]
    if not isinstance(v,list):return None
    allowed={'open','click_button','type','wait','read_display','create_file','create_folder','delete_selected','restore_selected','empty_trash','open_folder','go_up'}
    buttons=set('0123456789+-*/=.C');out=[]
    for x in v:
        if not isinstance(x,dict) or x.get('action') not in allowed:return None
        a=x['action']
        if a=='open':
            app=str(x.get('app','')).lower().replace('_',' ')
            if app not in {'calculator','notepad','file manager','trash'}:return None
            out.append({'action':'open','app':app})
        elif a=='click_button':
            label=str(x.get('label',''))
            if label not in buttons:return None
            out.append({'action':'click_button','label':label})
        elif a=='type':out.append({'action':'type','text':str(x.get('text',''))})
        elif a=='wait':
            try:sec=max(0,min(10,float(x.get('seconds',.3))))
            except:sec=.3
            out.append({'action':'wait','seconds':sec})
        elif a=='read_display':out.append({'action':'read_display','app':'calculator'})
        elif a in {'create_file','create_folder'}:out.append({'action':a,'name':str(x.get('name','New File.txt' if a=='create_file' else 'New Folder')),'text':str(x.get('text','')) if a=='create_file' else ''})
        else:out.append({'action':a})
    return out or None


def generate_plan(user_command,debug=True):
    plan=_deterministic(user_command)
    if plan: print('[planner] deterministic plan selected'); return plan
    payload={'model':OLLAMA_MODEL,'messages':[{'role':'system','content':SYSTEM},{'role':'user','content':user_command}], 'stream':False,'format':'json','options':{'temperature':0,'num_predict':800}}
    try:
        r=requests.post(OLLAMA_URL,json=payload,timeout=OLLAMA_TIMEOUT);r.raise_for_status();raw=r.json()['message']['content']
        if debug:print('[planner] model output:',repr(raw))
        plan=_clean(raw)
        if plan:return plan
        payload['messages'][-1]['content']='Return only valid JSON. Use only allowed actions. Preserve the task exactly.\n'+user_command
        r=requests.post(OLLAMA_URL,json=payload,timeout=OLLAMA_TIMEOUT);r.raise_for_status();plan=_clean(r.json()['message']['content'])
        if plan:return plan
        print('[planner] model returned no valid plan')
    except requests.exceptions.RequestException as e:print('[planner] Ollama unavailable:',e)
    except (KeyError,ValueError,TypeError) as e:print('[planner] Invalid Ollama response:',e)
    return None
