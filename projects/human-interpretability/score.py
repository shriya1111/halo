import json,sys,pathlib
root=pathlib.Path(__file__).parent
rows=[json.loads(s) for s in (root/'pairs.jsonl').read_text().splitlines()]
def score(pred):
 assert len(pred)==len(rows)
 correct=[v==r['label'] for v,r in zip(pred,rows)]
 return dict(accuracy=sum(correct)/len(rows),pair_accuracy=sum(all(correct[i:i+2]) for i in range(0,len(rows),2))/(len(rows)//2),missed_pause=sum(r['label']=='E' and p!='E' for r,p in zip(rows,pred)),predictions=pred)
if __name__=='__main__':
 if sys.argv[1]=='test':
  gold=[r['label'] for r in rows]
  assert score(gold)['pair_accuracy']==1 and score(['?']*24)['pair_accuracy']==0
  assert score(['C']+gold[1:])['accuracy']==1 and score(['E']+gold[1:])['pair_accuracy']==11/12
  print('scoring checks passed')
  sys.exit()
 import torch
 from transformers import AutoModelForCausalLM,AutoTokenizer,set_seed
 from peft import PeftModel
 base='Qwen/Qwen3-4B-Instruct-2507'
 tok=AutoTokenizer.from_pretrained(base,padding_side='left')
 model=AutoModelForCausalLM.from_pretrained(base,dtype=torch.bfloat16).cuda()
 if sys.argv[1]!='base' and sys.argv[1]!=base: model=PeftModel.from_pretrained(model,sys.argv[1])
 model.eval()
 prompts=[tok.apply_chat_template([dict(role='system',content=(root/'system.txt').read_text()),dict(role='user',content=r['prompt'])],tokenize=False,add_generation_prompt=True) for r in rows]
 batch=tok(prompts,padding=True,add_special_tokens=False,return_tensors='pt').to('cuda')
 for seed in map(int,sys.argv[2:] or [42,43,44]):
  set_seed(seed)
  with torch.inference_mode():
   ids=model.generate(**batch,max_new_tokens=4,do_sample=True,temperature=0.5,top_p=1.0,top_k=0,pad_token_id=tok.pad_token_id)
  pred=[x.strip() for x in tok.batch_decode(ids[:,batch.input_ids.shape[1]:],skip_special_tokens=True)]
  print(json.dumps(dict(model=sys.argv[1],seed=seed,**score(pred))),flush=True)
