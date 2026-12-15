"""No labels or language questions. Predict within the sorted 3,338-token pool directly from the neutral measurements."""
import numpy as np,json
def decode(grid):
    # [arm, neutral prompt, candidate], E minus each of 26 normalized omissions
    assert grid.shape==(30,12,3338)
    drops=grid[1,None,:,:].astype(float)-grid[3:29].astype(float)
    return drops.mean(1),drops[:,:6].mean(1),drops[:,6:].mean(1)
def predict(matrix):
    # A tied first place fails to recover
    hit=matrix.argmax(1);ties=(matrix==matrix.max(1,keepdims=True)).sum(1)>1
    return np.where(ties,-1,hit)
