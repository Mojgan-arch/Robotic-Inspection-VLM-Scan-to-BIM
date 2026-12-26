# Automated VLM inspection – Math Explanation

[Stage overview](README.md) · [Mathematics](MATH_EXPLANATION.md) · [Implementation](CODE_WALKTHROUGH.md)

Source files are in the parent module. Run project commands from the repository root unless specified. [Shared prerequisites and historical context](../MATH_EXPLANATION.md).

## Normalized visual grounding

Let $b=(l,t,r,d)\in[0,1000]^4$ be the proposed corner coordinates with $l<r$ and $t<d$. The continuous image rectangle in pixels is $(0.64l,0.48t,0.64r,0.48d)$ for these 640 by 480 images. For example $[100,200,600,700]$ becomes $[64,96,384,336]$. The width is 320 pixels and the height is 240 pixels. This is a geometric conversion only. It cannot certify part identity or physical dimensions.

~~~python
x,y,X,Y = [n*s for n,s in zip([100,200,600,700],(.64,.48,.64,.48))]
~~~

The three observations are correlated views of a single simulated scene. Agreement is not an accuracy estimate. No labeled bounding-box reference was used.


