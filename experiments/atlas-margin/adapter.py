"""Reversible all-position low rank update at L25."""
from contextlib import contextmanager
import mlx.core as mx
@contextmanager
def edit(model,U=None,V=None,trace=None):
    parent=model.model.layers[25].mlp
    old=parent.down_proj
    if U is not None:
        right=mx.array(U,dtype=mx.float32)
        left=mx.array(V.T.copy(),dtype=mx.float32)
    def project(x):
        y=old(x)
        if trace is not None:
            if x.shape[1]>1:
                j=x.shape[1]
                trace['full']=x
                trace['in']=x[:,-1,:].astype(mx.float32)
                trace['off']=mx.stack([x[:,j//4],x[:,j//2],x[:,j-2]],axis=1).astype(mx.float32)
            else:trace['next']=x[:,0,:].astype(mx.float32)
        if U is None:return y
        return (y.astype(mx.float32)+(x.astype(mx.float32)@right)@left).astype(y.dtype)
    try:
        parent.down_proj=project
        assert parent.down_proj is project
        yield
    finally:
        parent.down_proj=old
        assert parent.down_proj is old
