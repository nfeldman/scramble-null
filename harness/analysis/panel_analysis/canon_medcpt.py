"""MedCPT similarity for canonicalization — the semantic matcher canon.py asked for.

canon.py's difflib matcher scores lexical overlap. On paraphrased objections it fails:
five wordings of one objection score 0.02-0.44 against each other, well under any
threshold, so the string matcher treats each rephrasing as a distinct objection and the
recurrence rate of a real, recurring objection reads as near zero.

MedCPT (Jin et al., 2023, Bioinformatics; ncbi/MedCPT-Article-Encoder) is NCBI's
biomedical text encoder, contrastively trained on 255M PubMed click logs. It embeds each
objection's signature and scores cosine similarity, so two wordings of one mechanism land
close even with no shared words.

Three deliberate choices, each a methodology commitment:

  - ARTICLE ENCODER, not the query encoder. An objection is a couple of sentences of
    clinical/methodological prose — article-like, not query-like — and symmetric
    same-vs-different wants one encoder on both sides. (The query encoder is for the
    asymmetric query→document case, which is not this.)

  - LINEAGE-INDEPENDENT ON PURPOSE. MedCPT is a BERT trained by NCBI, not a Claude or
    GPT descendant, so it does not share the seat models' priors — a second measurement,
    not an echo. But it has its OWN biases (biomedical retrieval semantics), so it is
    never treated as ground truth. canon.agreement() against difflib is the honest
    readout, and the disagreement set is the result.

  - DEGRADES, never silently swaps. If torch/transformers or the weights are absent,
    importing medcpt_similarity raises, and the caller falls back to difflib. The string
    matcher stays the always-available baseline.

Its known blind spot, to be measured not assumed: MedCPT is trained on biomedical
retrieval, so pure-statistics objections (P1: estimand, multiplicity, identification) are
adjacent to its training distribution, not inside it. Expect a stronger lift on the
clinical objections (P2/P3/P4) than on the methodological ones. medcpt_report breaks the
gold set out by cluster so this is visible rather than hidden.
"""

from __future__ import annotations

import functools

_MODEL = "ncbi/MedCPT-Article-Encoder"
_MAX_TOKENS = 512


@functools.lru_cache(maxsize=1)
def _encoder():
    """Load MedCPT once. Raises if the ML stack is unavailable — the caller falls back."""
    import torch
    from transformers import AutoModel, AutoTokenizer

    tok = AutoTokenizer.from_pretrained(_MODEL)
    model = AutoModel.from_pretrained(_MODEL)
    model.eval()
    torch.set_grad_enabled(False)
    return tok, model, torch


@functools.lru_cache(maxsize=4096)
def _embed(text: str):
    """Embed one signature. Cached: a fan-out compares the same exemplar many times.

    MedCPT's article representation is the [CLS] / first-token hidden state of the last
    layer, per the model card — not mean-pooling.
    """
    tok, model, torch = _encoder()
    enc = tok(
        text or " ",
        truncation=True,
        max_length=_MAX_TOKENS,
        padding=True,
        return_tensors="pt",
    )
    out = model(**enc)
    vec = out.last_hidden_state[:, 0, :].squeeze(0)
    return vec / vec.norm()


def medcpt_similarity(a: str, b: str) -> float:
    """Cosine similarity of two signatures under MedCPT, in [0, 1].

    Cosine is naturally in [-1, 1]; unrelated biomedical text rarely goes negative, but
    clamp to [0, 1] so the value is a drop-in for difflib's ratio and a threshold means
    the same kind of thing (a floor on similarity) even if the scales differ. The scales
    DO differ, which is why MedCPT gets its own threshold sweep — a difflib threshold
    does not transfer.
    """
    va, vb = _embed(a), _embed(b)
    return max(0.0, min(1.0, float((va * vb).sum())))


_CE_MODEL = "ncbi/MedCPT-Cross-Encoder"


@functools.lru_cache(maxsize=1)
def _cross_encoder():
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    tok = AutoTokenizer.from_pretrained(_CE_MODEL)
    model = AutoModelForSequenceClassification.from_pretrained(_CE_MODEL)
    model.eval()
    torch.set_grad_enabled(False)
    return tok, model, torch


def _sigmoid(x: float) -> float:
    import math

    return 1.0 / (1.0 + math.exp(-x))


@functools.lru_cache(maxsize=8192)
def medcpt_ce_similarity(a: str, b: str) -> float:
    """Cross-encoder similarity: feed both signatures jointly, sigmoid the logit to [0,1].

    The bi-encoder embeds each text independently and cosines them, which on this corpus
    conflates topical relevance with claim identity — everything about one trial's §7 is
    topically near-identical, so same-objection and different-objection pairs land in the
    same cosine band (0.855-0.888) and no threshold separates them.

    The cross-encoder sees both texts in one forward pass and can attend across them, so
    it discriminates better (pair-accuracy 0.85 vs the bi-encoder's 0.73 on the labelled
    corpus). It is O(pairs) rather than O(texts), but the matcher only ever compares
    within a block and blocks are small, so the cost is fine.

    It still does not achieve clean separation: both MedCPT components are RELEVANCE
    models, and relevance is not identity. 0.85 is a real improvement over difflib's 0.50,
    not a solved problem — a paraphrase- or NLI-trained biomedical model is the untested
    next rung, and canon.agreement on real data is how you find out whether the residual
    error moves the recurrence rates.

    Symmetrised: the cross-encoder is not order-invariant, so average both directions. A
    similarity function that gave a≈b a different score from b≈a would make the greedy
    assignment depend on input order, which the sort is supposed to prevent.
    """
    tok, model, torch = _cross_encoder()

    def one(x: str, y: str) -> float:
        enc = tok(x or " ", y or " ", truncation=True, max_length=_MAX_TOKENS, return_tensors="pt")
        return float(model(**enc).logits.squeeze())

    return _sigmoid((one(a, b) + one(b, a)) / 2.0)


def available(cross_encoder: bool = False) -> bool:
    try:
        _cross_encoder() if cross_encoder else _encoder()
        return True
    except Exception:
        return False
