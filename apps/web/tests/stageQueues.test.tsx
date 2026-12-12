import { render, screen, within, fireEvent, waitFor } from '@testing-library/react';
import { expect, it, vi } from 'vitest';
import { StageQueues } from '@/components/admin/StageQueues';
import { api } from '@/lib/api';

vi.mock('@/lib/api',()=>({api:{get:vi.fn(),put:vi.fn()}}));
vi.mock('@/i18n/useT',()=>({useT:()=>({lang:'ru'})}));
const data={revision:4,models:[{id:'deepseek',configured:true},{id:'chatgpt_reserve',label:'Luna 6',configured:true},{id:'asus_qwen',configured:false,label:'GPU'}],
  stages:[{id:'plan',label:'План',origin:'manual',order:['chatgpt_reserve'],inherited:['deepseek']},
    {id:'author',label:'Уроки',origin:'env',order:['deepseek'],inherited:['deepseek'],default_origin:'env'}]};
async function open(){
  vi.clearAllMocks();
  vi.mocked(api.get).mockResolvedValue({data});
  render(<StageQueues revision={4} onSaved={vi.fn()}/>);
  fireEvent.click(screen.getByRole('button',{name:/Модели по этапам/}));
  return within(await screen.findByRole('group',{name:'Уроки'}));
}
it('keeps other explicit queues, blocks disconnected-only and retains stale edits',async()=>{
  vi.mocked(api.put).mockRejectedValue({response:{status:409}});
  const row=await open();
  fireEvent.change(row.getByLabelText('Добавить модель'),{target:{value:'asus_qwen'}});
  fireEvent.click(row.getByLabelText('Убрать DeepSeek · платный'));
  const save=screen.getByText('Сохранить очереди');
  expect(save).toBeDisabled();
  fireEvent.change(row.getByLabelText('Добавить модель'),{target:{value:'deepseek'}});
  fireEvent.click(save);
  await screen.findByText(/другим оператором/);
  expect(api.put).toHaveBeenCalledWith('/v1/admin/model-routing/stages',{revision:4,overrides:{plan:['chatgpt_reserve'],author:['asus_qwen','deepseek']}});
  expect(row.getByText(/1. GPU/)).toBeVisible();
  expect(save).toBeDisabled();
});
it('applies one model only after explicit save',async()=>{
  vi.mocked(api.put).mockResolvedValue({data:{...data,revision:5}});
  await open();
  fireEvent.change(screen.getByLabelText('Модели по этапам'),{target:{value:'chatgpt_reserve'}});
  fireEvent.click(screen.getByText('Применить ко всем'));
  expect(api.put).not.toHaveBeenCalled();
  fireEvent.click(screen.getByText('Сохранить очереди'));
  await waitFor(()=>expect(api.put).toHaveBeenCalledWith('/v1/admin/model-routing/stages',{revision:4,overrides:{plan:['chatgpt_reserve'],author:['chatgpt_reserve']}}));
});
