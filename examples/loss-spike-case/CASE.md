# Training Case

## Goal

Reduce recurrent loss spikes after warmup without lowering throughput by more than 5%.

## Files

- log: `files/train.log`
- config: `files/config.yaml`
- code: `files/train.py`
- notes: `files/observations.md`

## Notes

- Baseline run is stable for roughly the first 300 steps.
- Loss spikes appear after the scheduler reaches peak LR.
- GPU memory headroom is about 20%, so the issue does not look like OOM or fragmentation.
- Gradient clipping is currently disabled.
- Effective batch size is larger than in previous stable runs.

## Assistant Task

Read `program.md` and this case bundle. Then:

1. diagnose the likely bottleneck or failure mode
2. propose at most 3 targeted experiments
3. explain the success criterion for each experiment
4. recommend what to keep or discard after results come back

## Evidence Excerpts

### log:train.log

```text
step 000120 | loss: 2.481 | lr: 0.00080 | grad_norm: 0.91 | tok/sec: 138220
step 000160 | loss: 2.301 | lr: 0.00097 | grad_norm: 1.04 | tok/sec: 138105
step 000200 | loss: 2.214 | lr: 0.00110 | grad_norm: 1.21 | tok/sec: 137844
step 000240 | loss: 2.198 | lr: 0.00120 | grad_norm: 1.44 | tok/sec: 137892
step 000280 | loss: 2.173 | lr: 0.00120 | grad_norm: 1.91 | tok/sec: 137965
step 000320 | loss: 2.441 | lr: 0.00120 | grad_norm: 4.87 | tok/sec: 137731
step 000360 | loss: 2.612 | lr: 0.00120 | grad_norm: 5.44 | tok/sec: 137804
step 000400 | loss: 2.287 | lr: 0.00119 | grad_norm: 2.77 | tok/sec: 137955
step 000440 | loss: 2.531 | lr: 0.00118 | grad_norm: 5.16 | tok/sec: 137889
eval step 000440 | val_loss: 2.421
```

### config:config.yaml

```text
optimizer:
  name: adamw
  lr: 0.0012
  betas: [0.9, 0.95]
  weight_decay: 0.1
scheduler:
  type: cosine
  warmup_steps: 200
  min_lr_ratio: 0.1
training:
  micro_batch_size: 8
  grad_accum_steps: 8
  grad_clip: null
  precision: bf16
model:
  d_model: 1024
  n_layers: 24
```

### code:train.py

```text
for step, batch in enumerate(train_loader):
    loss = model_step(batch)
    loss.backward()
    if (step + 1) % grad_accum_steps == 0:
        optimizer.step()
        scheduler.step()
        optimizer.zero_grad(set_to_none=True)
```
