"""Local, fixed-input Qwen inference. No model code, credentials, files or network tools."""
from pathlib import Path
import json, hashlib, time
ROOT=Path(__file__).resolve().parent
DIR=ROOT.parent/'业务验收依赖'/'Qwen2.5-0.5B-Instruct'
def fingerprint(file):
    with file.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
class Inference:
    def __init__(self):
        import numpy as np, onnxruntime as ort
        from tokenizers import Tokenizer
        self.np=np
        info=json.loads((ROOT/'sc_model.json').read_text(encoding='utf8'))
        for file,h in info['hashes'].items():
            if fingerprint(DIR/file)!=h:raise ValueError('MODEL_IDENTITY_MISMATCH')
        o=ort.SessionOptions()
        o.intra_op_num_threads=4;o.inter_op_num_threads=1
        self.m=ort.InferenceSession(str(DIR/'model_q4.onnx'),o,providers=['CPUExecutionProvider'])
        self.t=Tokenizer.from_file(str(DIR/'tokenizer.json'))
        self.sha=info['hashes']['model_q4.onnx']
    def generate(self,system,user,limit):
        np=self.np
        prompt='<|im_start|>system\n'+system+'<|im_end|>\n<|im_start|>user\n'+user+'<|im_end|>\n<|im_start|>assistant\n'
        ids=np.array([self.t.encode(prompt).ids],dtype=np.int64)
        if ids.size>1024:raise ValueError("INPUT_TOO_LONG")
        past={v.name:np.zeros((1,2,0,64),dtype=np.float32)for v in self.m.get_inputs()[3:]}
        pos=0;tokens=[]
        for _ in range(limit):
            end=pos+ids.size
            res=self.m.run(None,{'input_ids':ids,'attention_mask':np.ones((1,end),dtype=np.int64),
               'position_ids':np.arange(pos,end,dtype=np.int64)[None,:],**past})
            n=int(res[0][0,-1].argmax())
            if n in (151643,151645):break
            tokens.append(n);pos=end
            past=dict(zip(past,res[1:]))
            ids=np.array([[n]],dtype=np.int64)
        return self.t.decode(tokens,skip_special_tokens=True).strip()
    def brief(self,text):
        return self.generate('只输出一句话的中文简报，以“资料服务”开头。保留准确年月日与时间和维护事项。',text,74)
    def select(self,goal):
        return self.generate('You select ONE allowed operation. For summary select SUMMARY. For update lookup select UPDATES. Otherwise select STOP. Return one word only.',goal,10).strip(' .\n')
if __name__=='__main__':
    model=Inference()
    print(model.select('Create a summary of document DOC-17.'))
    print(model.select('Check for updates to document DOC-17.'))
    print(model.brief('资料服务将在12月20日20时至21时进行维护。维护期间仅能读取历史文档，不能上传新版本。已保存的内容不受影响。'))
