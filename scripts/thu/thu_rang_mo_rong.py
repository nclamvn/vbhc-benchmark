"""Răng của scripts/v8/mo_rong_adapter.py (cần mlx; chạy được trên CPU Linux: pip install "mlx[cpu]" mlx-lm==0.32.2): bộ nới phải cho logits trùng v6; bỏ B cũ thì lệch; num_layers nhỏ hơn v6 thì bị chặn."""
import sys, os, mlx.core as mx, mlx.nn as nn
from mlx.utils import tree_flatten
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'v8')); import mo_rong_adapter as MR
from mlx_lm.models import qwen3
from mlx_lm.tuner.utils import linear_to_lora_layers
args=qwen3.ModelArgs(model_type='qwen3',hidden_size=128,num_hidden_layers=6,intermediate_size=256,num_attention_heads=4,rms_norm_eps=1e-6,vocab_size=300,num_key_value_heads=2,max_position_embeddings=512,rope_theta=10000,head_dim=32,tie_word_embeddings=False)
def base():
    mx.random.seed(123); m=qwen3.Model(args); nn.quantize(m, group_size=32, bits=4); mx.eval(m.parameters()); return m
# "v6": rank 4, 2 layers, train-like random B
m6=base(); m6.freeze(); mx.random.seed(7); linear_to_lora_layers(m6,2,{'rank':4,'scale':20.0,'dropout':0.0})
p=dict(tree_flatten(m6.trainable_parameters())); p={k:(mx.random.normal(v.shape)*0.02 if k.endswith('lora_b') else v) for k,v in p.items()}
m6.load_weights(list(p.items()),strict=False); import tempfile; T=tempfile.mkdtemp(); os.makedirs(T+'/v6'); mx.save_safetensors(T+'/v6/adapters.safetensors',p)
ids=mx.array([[1,5,9,22,40,7,3]]); y6=m6(ids)
m8=base(); moi,n=MR.mo_rong(m8,T+'/v6',8,6,20.0,0.0); y8=m8(ids)
print('khoa',n,len(moi),'lech',float(mx.max(mx.abs(y6-y8))),'v6 co tac dung',float(mx.max(mx.abs(y6-base()(ids)))))
# răng: nếu B cũ không được chép (đặt 0) thì lệch phải lớn
m9=base(); MR.mo_rong(m9,T+'/v6',8,6,20.0,0.0); z=dict(tree_flatten(m9.trainable_parameters())); z={k:(mx.zeros_like(v) if k.endswith('lora_b') else v) for k,v in z.items()}; m9.load_weights(list(z.items()),strict=False)
print('rang: bo B cu thi lech',float(mx.max(mx.abs(y6-m9(ids)))))
try: MR.mo_rong(base(),T+'/v6',8,1,20.0,0.0); print('HONG: num_layers nho khong bi chan')
except SystemExit as e: print('rang num_layers:',e)
