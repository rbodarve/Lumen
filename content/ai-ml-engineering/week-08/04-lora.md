---
id: w08-04-lora
title: "LoRA and parameter-efficient fine-tuning"
week: 8
order: 4
minutes: 50
objectives:
  - explain the low-rank update $W + \frac{\alpha}{r}BA$ and why B starts at zero
  - choose rank, alpha and which layers to adapt
  - count trainable parameters and the memory LoRA saves
  - describe QLoRA and what quantisation costs
  - merge or swap adapters at serving time
sources:
  - {id: umar-lora, scope: "Whole video: LoRA maths and implementation (online)"}
  - {id: mlabonne-nb-12-fine-tune-mistral-7b-with-qlora, scope: "QLoRA notebook (Colab, needs a GPU; read the config section)"}
verified: true
---
# LoRA and parameter-efficient fine-tuning

Full fine-tuning of a 7B model needs about 112 GB of GPU memory (lesson 1): out of reach for a laptop, and
expensive even in the cloud. **LoRA** (Low-Rank Adaptation) trains about 0.1% as many parameters, fits on
one modest GPU, and usually matches full fine-tuning on narrow tasks. It's how almost all open-model
fine-tuning is done today.

## The idea

Freeze the pretrained weight $W$ (shape $d_\text{out} \times d_\text{in}$) and learn a **low-rank** update:

$$W' = W + \frac{\alpha}{r} BA, \qquad B \in \mathbb{R}^{d_\text{out} \times r},\; A \in \mathbb{R}^{r \times d_\text{in}},\; r \ll d$$

Instead of $d^2$ numbers you train $2dr$. For $d = 4096$ and $r = 16$: 131k instead of 16.8M, or 0.8%.

The bet is that adapting a model to a narrow task needs only a **low-rank** change: a few directions, not a
full rewrite of every matrix. Empirically that's often true.

In the forward pass, both paths run and add:

```python
class LoRALinear(nn.Module):
    def __init__(self, base: nn.Linear, r=8, alpha=16):
        super().__init__()
        self.base = base
        for p in self.base.parameters():
            p.requires_grad = False                     # the pretrained weights are frozen
        self.r, self.alpha = r, alpha
        self.A = nn.Parameter(torch.randn(r, base.in_features) * 0.01)
        self.B = nn.Parameter(torch.zeros(base.out_features, r))     # zeros!

    def forward(self, x):
        return self.base(x) + (self.alpha / self.r) * (x @ self.A.T @ self.B.T)
```

**Why is $B$ zero at the start?** Then $BA = 0$, so the adapted model is *exactly* the pretrained model
before training begins. Training starts from the known-good point instead of a random perturbation, which
is what makes LoRA stable. (If both were zero, gradients would be zero too, so $A$ is random.)

**$\alpha/r$** is a scaling factor that keeps the update's size roughly independent of the rank, so you can
change $r$ without re-tuning the learning rate. A common setting is $\alpha = 2r$.

## Choosing rank and layers

| Choice | Typical | Notes |
|---|---|---|
| rank $r$ | 8-64 | higher = more capacity, more memory; 16 is a good default |
| $\alpha$ | $2r$ | scaling, not capacity |
| layers | attention projections (q, v), or all linear layers | adapting all linear layers (including the MLP) usually works best |
| dropout | 0-0.1 | mild regularisation on the adapter |
| learning rate | 1e-4 to 2e-4 | ~10× higher than full fine-tuning, since only small matrices move |

Applying $r = 16$ LoRA to the q and v projections of all 32 layers of Llama 3 8B gives **6.8M trainable
parameters, 0.085% of the model**. At 16 bytes each (weights, gradients and AdamW state), training those takes about 0.1 GB,
against about 128 GB for all 8B. The frozen base weights still need to be held (16 GB in bf16) but need no gradients or optimiser state.

## QLoRA

**QLoRA** goes further: quantise the frozen base model to **4-bit** and train LoRA adapters (in bf16) on top.
The base weights drop from 16 GB to about 4-5 GB for a 7-8B model, which is what makes fine-tuning on a
single consumer GPU possible.

The cost is some quality loss from quantisation, and slower steps (weights are dequantised on the fly).
Adapters stay in higher precision, so the trained update isn't degraded. On your 4 GB laptop GPU, even
QLoRA on 7B is tight; a 1-3B model is the realistic target, or rent a GPU for a few dollars an hour when
you need one.

## Serving adapters

Two options:

- **Merge**: compute $W + \frac{\alpha}{r}BA$ once and save it as a normal model. Inference then costs exactly
  what the base model costs (no extra latency), but you serve a whole separate model per task.
- **Keep separate**: load the base model once and attach small adapters (tens of MB) at request time. Servers
  such as vLLM can serve many LoRAs against one base model, which is ideal for per-customer or per-task
  variants.

The merged weights are identical to the two-path forward pass, up to floating-point error (exercise 2).

## Summary

- LoRA freezes $W$ and learns $\frac{\alpha}{r}BA$ with rank $r \ll d$: about 0.1% of the parameters.
- $B$ starts at zero so training begins exactly at the pretrained model; $A$ is random.
- $r$ 8-64 ($\alpha \approx 2r$), adapt attention projections or all linear layers, learning rate ~1e-4.
- Llama 3 8B, $r$ = 16 on q and v: 6.8M trainable parameters; ~0.1 GB of training memory for them instead of ~128 GB, plus the frozen base (16 GB).
- QLoRA quantises the frozen base to 4-bit, fitting single-GPU fine-tuning, at some quality and speed cost.
- Adapters can be merged into the weights or served separately, many against one base model.

**Watch / read next:** Umar Jamil's LoRA video (online); the QLoRA notebook's configuration section (Colab; a GPU is needed to run it).
