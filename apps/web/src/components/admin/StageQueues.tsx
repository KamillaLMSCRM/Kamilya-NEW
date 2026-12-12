import { useState } from 'react';
import { useT } from '@/i18n/useT';
import { api } from '@/lib/api';

type Stage = { id: string; label: string; order: string[]; inherited: string[]; origin: 'env' | 'default' | 'manual'; default_origin: 'default' | 'env' };
type Model = { id: string; label: string; configured: boolean };
type Data = { revision: number; models: Model[]; stages: Stage[] };

export function StageQueues({ revision, onSaved }: { revision: number; onSaved: () => void }) {
  const [data, setData] = useState<Data | null>(null);

  const { lang } = useT();
  const tr = (ru:string, kk:string, en:string) => lang === 'kk' ? kk : lang === 'en' ? en : ru;
  const labels: Record<string,string[]> = {
    source_prepare:['Құжатты дайындау','Document preparation'], source_editor:['Құжатты өңдеу','Document editing'],
    source_review:['Құжатты тәуелсіз тексеру','Independent document review'], plan:['Курс жоспары','Course plan'],
    author:['Сабақтар мен сұрақтар','Lessons and questions'], unit_review:['Модульді тексеру','Module review'],
    content_review:['Мазмұнды салыстыру','Content review'], editor:['Сабақтарды өңдеу','Lesson editing'],
    quiz_review:['Сұрақтар мен жауаптарды тексеру','Quiz review'], repair:['Сұрақтар мен шарттарды түзету','Question repair'],
    recheck:['Түзетілген сабақтарды тексеру','Corrected lesson recheck'], translation:['Курсты аудару','Course translation'],
  };
  const [open,setOpen] = useState(false);
  const [draft,setDraft] = useState<Record<string,string[]>>({});
  const [busy,setBusy] = useState(false);
  const [notice,setNotice] = useState('');
  const [stale,setStale] = useState(false);
  const [choice,setChoice] = useState('');
  const manual = (d:Data) => Object.fromEntries(d.stages.filter(s=>s.origin==='manual').map(s=>[s.id,s.order]));
  const conflict = stale || (data && revision > data.revision);
  const path='/v1/admin/model-routing/stages';
  async function sync(save:boolean) {
    if (busy || (save && (!data || conflict))) return;
    setBusy(true);
    setNotice('');
    try {
      const r = save ? await api.put<Data>(path,{revision:data?.revision,overrides:draft}) : await api.get<Data>(path);
      setDraft(manual(r.data));
      setData(r.data);
      setStale(false);
      setChoice('');
      if(save){
        setNotice(tr('Очереди сохранены','Кезектер сақталды','Queues saved'));
        onSaved();
      }
    } catch(err) {
      if ((err as {response?:{status:number}})?.response?.status===409) setStale(true);
      else setNotice(tr('Не удалось получить подтверждение. Проверьте настройки и обновите данные.','Растау алынбады. Баптауларды тексеріп, жаңартыңыз.','Could not confirm. Check configuration and reload.'));
    } finally { setBusy(false); }
  }
  const title=tr('Модели по этапам','Кезеңдер бойынша модельдер','Models by stage');
  const button='rounded-md border px-3 py-2 text-sm disabled:opacity-40 hover:bg-slate-100';
  const name=(id:string)=> id==='deepseek'?tr('DeepSeek · платный','DeepSeek · ақылы','DeepSeek · paid'):data?.models.find(m=>m.id===id)?.label || id;
  const configured=(id:string)=>data?.models.some(m=>m.id===id && m.configured);
  const reset=tr('По умолчанию','Әдепкі','Use default');
  const orderOf=(s:Stage)=>draft[s.id] ?? s.inherited;
  const invalid=data?.stages.some(s=>draft[s.id] && !orderOf(s).some(configured));
  return <section className="rounded-xl border bg-white p-4">
    <button className={button} type="button" aria-expanded={open} disabled={busy}
      onClick={()=>{if(!open && !data) void sync(false);setOpen(!open);}}>{title} {open?'−':'+'}</button>
    {open && <div className="mt-3 space-y-3 text-sm">
      <p>{tr('Для новых заданий всех организаций. Первая модель основная, остальные подключаются по порядку при недоступности. Вызовы платного DeepSeek тарифицируются.','Барлық ұйымдардың жаңа тапсырмаларына қолданылады. Негізгі модель қолжетімсіз болса, келесісі қосылады. Ақылы DeepSeek сұраулары төленеді.','Applies to new jobs across organizations. If unavailable, the next model is tried in order. Paid DeepSeek incurs charges.')}</p>
      {notice && <p role="status">{notice}</p>}
      {conflict && <p role="alert">{tr('Настройки изменены другим оператором. Обновление сбросит ваши несохранённые изменения.','Баптаулар өзгерді. Жаңартқанда сақталмаған өзгерістер жойылады.','Settings changed. Reload discards local edits.')}</p>}
      {(!data || conflict || notice) && <button className={button} disabled={busy} onClick={()=>void sync(false)}>{tr('Загрузить заново','Қайта жүктеу','Reload')}</button>}
      {data && <fieldset disabled={busy || !!conflict} className="space-y-3">
        <div className="flex flex-wrap gap-2">
          <select className={button} aria-label={title} value={choice} onChange={e=>setChoice(e.target.value)}>
            <option value="">{tr('Одна модель для всех этапов','Барлық кезеңге бір модель','One model for all stages')}</option>
            {data.models.filter(m=>m.configured).map(m=><option key={m.id} value={m.id}>{name(m.id)}</option>)}
          </select>
          <button className={button} disabled={!choice} onClick={()=>{setNotice('');setDraft(Object.fromEntries(data.stages.map(s=>[s.id,[choice]])));}}>{tr('Применить ко всем','Барлығына қолдану','Apply to all')}</button>
          <button className={button} onClick={()=>{setDraft({});setNotice('');}}>{tr('Сбросить все очереди','Барлығын қалпына келтіру','Reset all queues')}</button>
        </div>
        {data.stages.map(s=>{
          const ids=orderOf(s);
          const change=(list?:string[])=>{const next={...draft};if(list) next[s.id]=list;else delete next[s.id];setDraft(next);setNotice('');};
          const move=(i:number,j:number)=>{const copy=[...ids];[copy[i],copy[j]]=[copy[j],copy[i]];change(copy);};
          const label=labels[s.id]?tr(s.label,...labels[s.id] as [string,string]):s.label;
          return <div key={s.id} role="group" aria-label={label} className="grid gap-2 border-t pt-3 lg:grid-cols-[15rem_1fr]">
            <div><strong>{label}</strong><p>{draft[s.id]?tr('Вручную','Қолмен','Manual'):s.default_origin==='env'?tr('Из переменной','Айнымалыдан','Environment'):reset}</p></div>
            <div className="flex flex-wrap items-center gap-2">
              {ids.map((id,i)=><div className="flex items-center gap-1 rounded-lg bg-slate-100 px-2 py-1" key={id}>
                <span>{i+1}. {name(id)} {!configured(id) && tr('· не подключена, пропуск','· қосылмаған','· offline, skipped')}</span>
                {([[-1,'←',tr('Раньше','Алға','Earlier')],[1,'→',tr('Позже','Кейін','Later')],[0,'×',tr('Убрать','Алу','Remove')]] as const).map(([d,icon,action])=>
                  <button key={d} className="p-1 disabled:opacity-30" aria-label={action+' '+name(id)} disabled={d?i+d<0||i+d>=ids.length:ids.length===1} onClick={()=>d?move(i,i+d):change(ids.filter(k=>k!==id))}>{icon}</button>)}
              </div>)}
              <select className={button} aria-label={tr('Добавить модель','Модель қосу','Add model')} value="" onChange={e=>{if(e.target.value)change([...ids,e.target.value]);}}>
                <option value="">{tr('+ Модель','+ Модель','+ Model')}</option>
                {data.models.filter(m=>!ids.includes(m.id)).map(m=><option key={m.id} value={m.id} disabled={!m.configured && !m.id.startsWith('asus_')}>{name(m.id)} {!m.configured && tr('· не подключена','· қосылмаған','· offline')}</option>)}
              </select>
              {draft[s.id] && <button className={button} onClick={()=>change()}>{reset}</button>}
            </div>
          </div>;
        })}
        {invalid && <p role="alert">{tr('В каждой очереди нужна подключённая модель','Әр кезекте қосылған модель қажет','Each queue needs a configured model')}</p>}
        <button className="rounded-lg bg-blue-700 px-4 py-2 text-white disabled:opacity-40" disabled={invalid || JSON.stringify(manual(data))===JSON.stringify(draft)} onClick={()=>void sync(true)}>{tr('Сохранить очереди','Кезектерді сақтау','Save queues')}</button>
      </fieldset>}
    </div>}
  </section>;
}
