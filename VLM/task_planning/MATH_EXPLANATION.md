# Hierarchical evidence planning mathematics

## Historical support and association

Let $S_t$ be earlier accepted view identifiers, and $L_t$ the prior memory landmarks. Both are finite sets. A fresh positive observation without history opens a comparison branch. Reassociation requires exactly one landmark with a supporting view in $S_t$ and a valid earlier projection. An absent observation after an accepted view requires clarification. A negative observation without a projected or previously accepted target permits searching recorded views.

Horizontal estimates $u$ and $\hat u$ use the same normalized image width from 0 to 1000. Their scalar residual is $e=|u-\hat u|$. At 640 pixels the heuristic bound $e\le250$ corresponds to 160 pixels. For B, $|500-350.1|=149.9$ units, about 95.94 pixels. The remembered surface and the assembly centre differ, so passing the gate supports a candidate, not an identity claim.

~~~python
if expected is None or abs(obs["center_x"]-expected)>250:
    return "CLARIFY"
~~~

## Choice and precedence

For a branch $b$ with permitted tasks $A_b$, let $H$ contain earlier suggestions. The offered set is $A_b\setminus H$ if nonempty, otherwise $A_b$. All are dimensionless task codes. The model selects an integer index into the offered task list. For a list of length $n$, valid codes are $0$ through $n-1$. Each code retrieves one predefined question. For example after CHECK_DRIVE the next INSPECT list omits CHECK_DRIVE when alternatives remain.

~~~python
allowed=[a for a in TASKS[stage] if a not in tasks] or TASKS[stage]
~~~

Let $D$ denote supported milestones. A pending milestone $j$ is ready if its prerequisites $P_j\subseteq D$. One accepted view supports localization of a candidate and two associated views support comparison. With three accepted views and no independent identifier, $D=\{find,match\}$, so identity is ready and asset-specific inspection remains blocked.

~~~python
if len(accepted)>=2:
    done.add("match")
~~~

The raw conflict flag compares the previous model output with the earlier visibility contract. An absent and cautious CLARIFY pair violates that particular contract but is not inherently unsafe. The new stages use different semantics. Branch compliance does not measure recognition accuracy or improvement in the underlying model.
