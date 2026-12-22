# auto-grill answers for the user, up to a gate

`auto-grill` runs a grilling session and answers it itself, then stops until a person has ruled on every one-way door. These are the choices that let it do so without loosening the skills it calls.

- **`to-spec` and `to-tickets` are model-invoked.** `auto-grill` must reach both, and a skill can never call a user-invoked one. The rule stands; these two stopped falling under it. Their descriptions stay narrow so that neither starts unasked. If one does, move its body into a new model-invoked skill and keep the command as the front door.
- **`to-spec` ends its turn at the seam check.** Now that an agent can start it, that check is what stops an unasked spec. Before this change it often published first and asked afterwards.
- **Callees name `auto-grill`.** `grilling`, `domain-modeling`, `to-spec` and `to-tickets` each lift their wait for that one caller. A general "when another skill called this" would let any caller answer for the user, a fault `grilling` has already had.
- **Drafts are held in the decision record.** Terms and ADRs reach the repo only after the gate, so an interrupted run leaves nothing unapproved where other agents read it as in force.
- **`auto-grill` mirrors the body of `grill-with-docs`.** That skill stays user-invoked, so `auto-grill` makes the same two calls, to `grilling` and `domain-modeling`. A change to one needs the same change in the other.
- **The gate is an instruction, not a lock.** No enforcement works in every harness, so verdicts quote the person's words and the record is read again from disk before the gate opens.
