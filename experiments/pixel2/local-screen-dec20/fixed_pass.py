"""Captured full forward/backward for single-microbatch H updates. No optimizer step."""
import torch
class FixedPass:
 def __init__(self,model,loss_call,sample,scale):
  self.model=model
  self.inputs=[a.clone() for a in sample]
  self.scale=scale.clone()
  self.call=loss_call
  def body():
   self.model.zero_grad(set_to_none=True)
   self.loss=self.call(*self.inputs)
   (self.loss*self.scale).backward()
  stream=torch.cuda.Stream()
  stream.wait_stream(torch.cuda.current_stream())
  with torch.cuda.stream(stream):
   for _ in range(3):body()
  torch.cuda.current_stream().wait_stream(stream)
  self.graph=torch.cuda.CUDAGraph()
  with torch.cuda.graph(self.graph,stream=stream):body()
  self.params=[(p,p.grad) for p in self.model.parameters()]
 def replay(self,inputs,scale):
  if len(inputs)!=len(self.inputs):raise ValueError('input count')
  for x,y in zip(self.inputs,inputs):
   if x.shape!=y.shape or x.dtype!=y.dtype or x.device!=y.device:raise ValueError('shape, dtype or device mismatch')
   x.copy_(y)
  self.scale.copy_(scale)
  for p,g in self.params:p.grad=g
  self.graph.replay()
  return self.loss
