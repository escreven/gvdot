.. currentmodule:: gvdot

.. _reference-doc:

Reference
=========

Many methods accept identifier and attribute value assignment parameters.  See
the :ref:`discussion_ids`, :ref:`discussion_attributes`, and
:ref:`discussion_roles` discussions.  The terms *define*, *establish*, and
*amend* are :ref:`defined here<discussion_terms>`.

Support for building :ref:`Graphviz HTML<markup_module>` is documented in a
separate section.


Dot and Block
-------------

.. autoclass:: Dot
    :show-inheritance:

.. autoclass:: Block

.. container:: custom-box

    **NOTE**: The methods of :class:`Dot` and :class:`Block` described below
    are organized by category, not by class.  Keep in mind that each
    :class:`Block` method is also a method of :class:`Dot`.


Theme Methods
~~~~~~~~~~~~~

.. automethod:: Dot.use_theme

    See also the :ref:`discussion_themes` discussion.

Graph Methods
~~~~~~~~~~~~~

.. automethod:: Dot.graph_role
.. automethod:: Block.graph_default
.. automethod:: Block.graph

Node Methods
~~~~~~~~~~~~

.. automethod:: Dot.node_role
.. automethod:: Block.node_default
.. automethod:: Block.node
.. automethod:: Block.node_define
.. automethod:: Block.node_update
.. automethod:: Block.node_is_defined

Edge Methods
~~~~~~~~~~~~

.. automethod:: Dot.edge_role
.. automethod:: Block.edge_default
.. automethod:: Block.edge

    See also the :ref:`discussion_multigraphs` discussion.

.. automethod:: Block.edge_define
.. automethod:: Block.edge_update
.. automethod:: Block.edge_is_defined

Subgraph Methods
~~~~~~~~~~~~~~~~

.. automethod:: Block.subgraph

    See also the :ref:`discussion_subgraphs` discussion.

.. automethod:: Block.subgraph_define
.. automethod:: Block.subgraph_update

Render Methods
~~~~~~~~~~~~~~

.. automethod:: Dot.__str__

    See also the :ref:`DOT language representation <discussion_str>`
    discussion.

.. automethod:: Dot.to_rendered
.. automethod:: Dot.to_svg
.. automethod:: Dot.save
.. automethod:: Dot.show
.. automethod:: Dot.show_source


Other Methods
~~~~~~~~~~~~~

.. automethod:: Dot.is_multigraph
.. automethod:: Dot.copy
.. automethod:: Dot.all_role
.. automethod:: Block.all_default
.. automethod:: Block.parent
.. automethod:: Block.dot

Supporting Types
----------------

.. autotype:: gvdot._core.ID
.. autoclass:: Markup

    For more, see the :ref:`markup_module` section.

.. autoclass:: Nonce

    See also the :ref:`discussion_nonces` discussion.

.. autotype:: gvdot._core.AttrSpec

    See also the :ref:`multiple_roles` discussion.

.. autotype:: gvdot._core.CompassPoint
.. autoclass:: Port


Functions
---------

.. autofunction:: impose_order

    See also the :ref:`imposing_order` discussion.

.. autofunction:: probe

.. autofunction:: force_ascii_svg_show

Exceptions
----------

.. autoexception:: InvocationException
    :members:

.. autoexception:: ProcessException
    :members:

.. autoexception:: TimeoutException
    :members:

.. autoexception:: ShowException
    :members:

.. autoexception:: ProbeException
    :members:
