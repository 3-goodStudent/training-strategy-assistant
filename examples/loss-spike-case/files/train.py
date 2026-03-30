for step, batch in enumerate(train_loader):
    loss = model_step(batch)
    loss.backward()
    if (step + 1) % grad_accum_steps == 0:
        optimizer.step()
        scheduler.step()
        optimizer.zero_grad(set_to_none=True)
