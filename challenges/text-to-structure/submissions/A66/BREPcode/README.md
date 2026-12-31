Submission by pull request, as the challenge README allows. All files are in `challenges/text-to-structure/submissions/A66/BREPcode/`. Self-checked, not yet verified. Same design family and the same open material question as #4 (A65).

### Case ID
A66

### Dataset version
v0.56

### Geometry file
`design.step` in this PR (millimetres, challenge frame).

### Mass (kg)
0.02148

### First natural frequency (Hz)
108.7

### Max von Mises per load case (MPa)
x: 21.8
y: 16.6
z: 17.7

### Images of the design
<img width="700" alt="A66 bracket, cut open" src="https://raw.githubusercontent.com/RandoTechNerd/T2S/submission/A66-brepcode/challenges/text-to-structure/submissions/A66/BREPcode/a66_bracket_cutaway.png" />

### Manufacturing method
Additive manufacturing

### Manufacturing detail
LPBF in a printable 6061 (for example A6061-RAM2), T6. The four fastener holes are drilled and tapped after printing. The part is a closed thin-walled box and cannot be milled. **Please rule on M6**, as asked in #4: it was analysed with the case's 6061-T6 values, but wrought 6061 itself does not print well.

### Must-have compliance
- [x] M1 Strength
- [x] M2 Frequency (or the case has no floor)
- [x] M3 Mass (or the case has no mass limit)
- [x] M4 Keep-outs
- [x] M5 Interfaces
- [ ] M6 Material (see the question above)
- [x] M7 Manufacturable
- [x] M8 Installable

### Modeling assumptions
- gmsh 4.12, second-order tets (190,701 nodes, 127,356 elements), 0.40 mm at the fixed holes (0.14 D), 1.6 mm elsewhere. CalculiX 2.21.
- E = 68.9 GPa, Poisson's ratio 0.33, 2700 kg/m3, yield 276 MPa.
- All nodes on the CF1 and CF2 hole faces fixed in every translation.
- 2 kg point mass at the JSON load location, tied to the ML1 and ML2 hole faces by an RBE3 written as explicit equations (mean motion plus least-squares rotation, no added stiffness), with area-consistent node weights (mid-side nodes A/3, corner nodes 0).
- Three static cases at 2 g on the component and on the bracket's own mass. Stress within 0.15 D of a fixed hole face is excluded.
- First frequency from the 3 x 3 flexibility of the CG under the three static cases. On A65 this agreed with a full eigen solve to 0.1 Hz; the eigen solve was not repeated for this case.


### Method category
Human in the loop

### Tool or model used
BREPcode (code-CAD on an exact B-rep kernel, brepcode.com) driven by Claude through its MCP bridge. gmsh + CalculiX for the check (`check_fea.py` in this PR).

### Super Intelligence (SI) entries - prompt, number of attempts, human editing, time or cost
The A65 parametric model, re-pointed at this case's fasteners by the agent and re-tuned. No human edits to the geometry.

### Extra-credit claims, with evidence
- Editable CAD: the `.brepcode.js` file in this PR, every dimension a named parameter.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
