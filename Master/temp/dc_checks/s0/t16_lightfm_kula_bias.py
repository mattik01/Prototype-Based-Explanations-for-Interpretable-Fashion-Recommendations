# t16 — LightFM's feature-composed item bias (Kula 2015, Eq. 1; RecSys with use_bias on a
# FeatureEmbedding item branch): b_i = Σ_f b_f (+ ID bias row), no global term, zero init,
# use_bias=0 and the stock per-ID bias untouched, cold ID-row step covers the bias table.
import os
import shutil
import tempfile

import numpy as np
import torch

from _harness import make_check

from feature_extraction.feature_extractor_factories import FeatureExtractorFactory
from feature_extraction.feature_extractors import FeatureEmbedding
from feature_extraction.feature_ids import inject_feature_ids
from rec_sys.rec_sys import RecSys
from utilities.cold_eval import drop_cold_id_rows, impute_cold_id_rows

check, fails = make_check()
tmp = tempfile.mkdtemp(prefix='s0_t16_')
N_USERS, N_ITEMS, D = 10, 6, 8
rows = [(0, 'blue', 'square'), (1, 'green', 'circle'), (2, 'red', 'stripe'),
        (3, 'blue', 'circle'), (4, 'green', 'stripe'), (5, 'blue', 'square')]
with open(os.path.join(tmp, 'item_features.csv'), 'w') as f:
    f.write('item_id,color,shape\n' + '\n'.join(','.join(map(str, r)) for r in rows) + '\n')
with open(os.path.join(tmp, 'cold_items.csv'), 'w') as f:
    f.write('item_id\n4\n5\n')


def spec(ft_type, use_id=True):
    if ft_type == 'detached':
        return {'ft_type': 'detached', 'embedding_dim': D,
                'user_ft_ext_param': {'ft_type': 'embedding'}, 'item_ft_ext_param': {'ft_type': 'embedding'}}
    return inject_feature_ids({'ft_type': 'lightfm', 'embedding_dim': D,
                               'user_ft_ext_param': {'ft_type': 'embedding'},
                               'item_ft_ext_param': {'ft_type': 'lightfm', 'use_id_feature': use_id,
                                                     'feature_fields': ['color', 'shape']}}, tmp)


def build(param, use_bias, seed=7):
    torch.manual_seed(seed)
    u_fe, i_fe = FeatureExtractorFactory.create_models(param, N_USERS, N_ITEMS)
    rec = RecSys(N_USERS, N_ITEMS, {'use_bias': use_bias}, u_fe, i_fe, 'bce')
    rec.init_parameters()
    return rec.eval()


u = torch.tensor([0, 3, 7, 9])
i = torch.tensor([[0, 1, 5], [2, 3, 4], [5, 0, 1], [4, 4, 2]])

# 1. use_bias=0: no bias parameters at all, and the composition tables match the biased build
m0, m1 = build(spec('lightfm'), 0), build(spec('lightfm'), 1)
check("use_bias=0 has no bias keys", not any('bias' in k for k in m0.state_dict()), str(list(m0.state_dict())))
check("biased build: item bias is a width-1 FeatureEmbedding, no global term",
      isinstance(m1.item_bias, FeatureEmbedding) and m1.item_bias.embedding_dim == 1 and m1.global_bias is None
      and 'global_bias' not in m1.state_dict(), str(list(m1.state_dict())))
check("bias table rows = feature vocab + item IDs",
      tuple(m1.item_bias.embedding_layer.weight.shape) == (6 + N_ITEMS, 1),
      str(tuple(m1.item_bias.embedding_layer.weight.shape)))
check("biases start at zero -> scores equal the plain dot",
      float(m1.item_bias.embedding_layer.weight.abs().sum()) == 0 and float(m1.user_bias.weight.abs().sum()) == 0)

# 2. the score is q_u·p_i + b_u + Σ_f b_f (+ ID bias), nothing else
with torch.no_grad():
    plain = m1(u, i).clone()
    torch.manual_seed(1)
    m1.item_bias.embedding_layer.weight.normal_()
    m1.user_bias.weight.normal_()
    bt = m1.item_bias.embedding_layer.weight[:, 0]
    fid = m1.item_feature_extractor.feature_ids
    b_i = bt[fid].sum(-1) + bt[6 + torch.arange(N_ITEMS)]
    want = plain + m1.user_bias.weight[u] + b_i[i]
    got = m1(u, i)
check("score = dot + b_u + Σ_f b_f + b_ID", torch.allclose(got, want, atol=1e-6),
      f"max |Δ| = {float((got - want).abs().max()):.2e}")

# 3. tags-only: bias has feature rows only; signature twins (items 0 and 5) share their bias
mt = build(spec('lightfm', use_id=False), 1)
with torch.no_grad():
    mt.item_bias.embedding_layer.weight.normal_()
    b = mt.item_bias(torch.arange(N_ITEMS)).squeeze(-1)
check("tags-only bias table has no ID rows", tuple(mt.item_bias.embedding_layer.weight.shape) == (6, 1))
check("twins share the composed bias, others differ", bool(b[0] == b[5]) and bool(b[0] != b[1]), str(b.tolist()))

# 4. stock per-ID bias (mf) untouched: same keys as before, global term kept
ms = build(spec('detached'), 1)
check("mf keeps per-ID biases + global term",
      {'user_bias.weight', 'item_bias.weight', 'global_bias'} <= set(ms.state_dict())
      and isinstance(ms.item_bias, torch.nn.Embedding))

# 5. gradients reach the feature bias rows; checkpoint round-trips
m1.train()
loss = m1.loss_func(m1(u, i), torch.tensor([[1., 0., 0.]] * 4))
loss.backward()
g = m1.item_bias.embedding_layer.weight.grad
check("gradient reaches feature bias rows", g is not None and float(g[:6].abs().sum()) > 0)
m2 = build(spec('lightfm'), 1, seed=99)
m2.load_state_dict(m1.state_dict())
m1.eval()
with torch.no_grad():
    check("checkpoint round-trip reproduces scores", torch.equal(m2(u, i), m1(u, i)))

# 6. cold ID-row step covers the bias table (cold items 4, 5); feature bias rows untouched
for name, step in (('drop', drop_cold_id_rows), ('impute_mean', impute_cold_id_rows)):
    m = build(spec('lightfm'), 1)
    with torch.no_grad():
        m.item_bias.embedding_layer.weight.normal_()
    before = m.item_bias.embedding_layer.weight.detach().clone()
    info = step(m, tmp)
    after = m.item_bias.embedding_layer.weight.detach()
    want_cold = torch.zeros(2, 1) if name == 'drop' else before[6:10].mean(0, keepdim=True).expand(2, 1)
    check(f"{name}: cold ID bias rows set, warm + feature rows untouched",
          info is not None and torch.allclose(after[10:12], want_cold) and torch.equal(after[:10], before[:10]),
          str(info))

shutil.rmtree(tmp)
print(f"\n{'ALL PASS' if not fails else 'FAILS: ' + str(fails)}")
raise SystemExit(1 if fails else 0)
