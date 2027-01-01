.. code-block:: python

    from gvdot.markup import with_line_breaks, Bold

    dot = Dot().graph(rankdir="LR", labelloc='t')
    dot.node_default(shape="box", margin=0.10, width=0)
    dot.graph(label=Bold(with_line_breaks("A Multiline\nExample\n\n")))
    dot.node(1, label=with_line_breaks("Align\nleft", align="left"))
    dot.node(2, label=with_line_breaks("Align\nright", align="right"))
    dot.edge(1,2)
    dot.save("multiline.svg")
