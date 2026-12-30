.. currentmodule:: gvdot

.. |br| raw:: html

   <br />

SQLite Schema Diagrammer
========================

Schema Representation
---------------------

We create a general-purpose SQLite schema diagrammer that depicts tables and
their columns along with foreign key references between the tables.  We
represent a schema as a dictionary of ``Table`` objects.  Tables have

.. rst-class:: nice-list

    * A dictionary of ``Column`` objects specifying a database column's name,
      type, and nullability, as well as whether or not the column is generated,
      has a default value, is part of the table's primary key, or is part of a
      unique index.

    * A list of ``ForeignKey`` objects which are references from the tables.
      Foreign keys include the from (referencing) and to (referenced) tables
      along with the participating columns of each.  A SQLite foreign key may
      have implicit referenced columns, in which case the ``to_cols`` attribute
      will be None.

``ForeignKey`` has two methods:

.. rst-class:: nice-list

    * ``mandatory()`` which is True if and only if none of the referencing
      columns is nullable, and

    * ``identifying()`` which is True if and only if all referencing columns
      are part of the referencing table's primary key.


.. code:: python

    type Schema = dict[str,Table]

    @dataclass
    class Table:
        name       : str
        columns    : dict[str,Column]
        references : list[ForeignKey]

    @dataclass
    class Column:
        name      : str
        type      : str
        nullable  : bool
        generated : bool
        default   : bool
        pk        : bool
        unique    : bool

    @dataclass
    class ForeignKey:
        from_table: Table
        to_table  : Table
        from_cols : tuple[Column,...]
        to_cols   : tuple[Column,...] | None

        def mandatory(self) -> bool:
            return not any(col.nullable for col in self.from_cols)

        def identifying(self) -> bool:
            return all(col.pk for col in self.from_cols)

SQLite uses case-insensitive name comparison for the ASCII portion of names.
Function ``fold_name(name)`` maps all uppercase ASCII characters of ``name`` to
lowercase.  Schema dictionaries (table and column) use keys returned by
``fold_name``.

.. code:: python

    def fold_name(name: str) -> str:
        return name.translate(_ASCII_LOWER)

    _ASCII_LOWER = str.maketrans(
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
        "abcdefghijklmnopqrstuvwxyz",
    )


Schema Loading
--------------

Function ``load_schema(connection)`` returns a schema given a SQLite database
connection by querying the built-in table ``sqlite_schema`` and various virtual
table functions such as ``pragma_table_xinfo()``.

.. code:: python

    def load_schema(connection:sqlite3.Connection) -> Schema:

        def query(sql:str, **parameters) -> list[tuple]:
            with closing(connection.execute(sql, parameters)) as cursor:
                return cursor.fetchall()

        #
        # Populate the schema with tables from the database, without columns or
        # foreign keys yet.
        #

        schema:dict[str,Table] = {
            fold_name(name): Table(name,{},[])
            for (name,) in query("""
                select name from sqlite_schema
                where type = 'table'""")
        }

        #
        # Load table columns.  unique_cols are table columns participating in a
        # unique index.  Primary keys that alias rowid can never be null, even if
        # they lack a "not null" declaration.
        #

        for table in schema.values():

            unique_cols = {
                fold_name(name)
                for (name,) in query("""
                    select index_info.name
                    from pragma_index_list(:table_name,'main') index_list,
                         pragma_index_info(index_list.name,'main') index_info
                    where index_list."unique" = 1 and index_info.name is not null;
                    """, table_name=table.name)
            }

            pk_is_rowid = not query("""
                select 1
                from pragma_index_list(:table_name,'main')
                where origin = 'pk'""", table_name=table.name)

            for name, type, notnull, default, pk, hidden in query("""
                    select name, type, "notnull", dflt_value, pk, hidden
                    from pragma_table_xinfo(:table_name,'main')
                    where hidden <> 1""", table_name=table.name):
                objname = fold_name(name)
                table.columns[objname] = Column(name=name, type=type,
                    nullable=not (notnull or pk and pk_is_rowid),
                    default=(default is not None), pk=bool(pk),
                    generated=(hidden in (2,3)), unique=objname in unique_cols)

        #
        # Load foreign keys.  SQLite allows foreign keys to reference non-existent
        # tables or columns.  The diagrammer does not.
        #

        for table in schema.values():

            group:dict[int,list[tuple[str,str,str]]] = defaultdict(list)

            for id, to_table, from_col, to_col in query("""
                    select id, "table", "from", "to"
                    from pragma_foreign_key_list(:table_name,'main')
                    """, table_name=table.name):
                group[id].append((to_table,from_col,to_col))

            for id, refs in group.items():
                try:
                    to_table = schema[fold_name(refs[0][0])]
                    to_cols = (None if refs[0][2] is None else
                               tuple(to_table.columns[fold_name(ref[2])]
                                     for ref in refs))
                except KeyError:
                    raise RuntimeError(f"Dangling foreign key from {table.name}")
                from_cols = tuple(table.columns[fold_name(ref[1])] for ref in refs)
                table.references.append(
                    ForeignKey(from_table=table, to_table=to_table,
                               from_cols=from_cols, to_cols=to_cols))

        return schema


Sample Database
---------------

The gvdot `examples <https://github.com/escreven/gvdot/tree/main/examples>`_
directory on GitHub includes a simplified university course registration
database named ``registration.sqlite``.

.. code:: python

    with closing(sqlite3.connect(
            "file:registration.sqlite?mode=ro",
            uri=True, autocommit=True)) as connection:
        registration_schema = load_schema(connection)

We can better understand the schema data by inspecting the ``section`` table
from that database.

.. code:: python

    from pprint import pprint
    pprint(registration_schema[fold_name('section')],depth=3)

which prints

.. code:: text

    Table(name='section',
          columns={'class_id': Column(name='class_id',
                                      type='INTEGER',
                                      nullable=False,
                                      generated=False,
                                      default=False,
                                      pk=True,
                                      unique=True),
                   'lead_ta_id': Column(name='lead_ta_id',
                                        type='INTEGER',
                                        nullable=True,
                                        generated=False,
                                        default=False,
                                        pk=False,
                                        unique=False),
                   'section_no': Column(name='section_no',
                                        type='INTEGER',
                                        nullable=False,
                                        generated=False,
                                        default=False,
                                        pk=True,
                                        unique=True)},
          references=[ForeignKey(from_table=...,
                                 to_table=Table(name='assistant',
                                                columns={...},
                                                references=[...]),
                                 from_cols=(...),
                                 to_cols=None),
                      ForeignKey(from_table=...,
                                 to_table=Table(name='class',
                                                columns={...},
                                                references=[...]),
                                 from_cols=(...,),
                                 to_cols=None)])


Node Labels
-----------

Our diagram will be a directed graph where each database table is a node and
each foreign key is an edge.  Since we want to show the database columns of
each table as part of the node, Graphviz HTML labels are the best choice.

Each node label will be an HTML table with a row for the database table name
and rows for each database column.  Database column rows will have four cells:
tag, name, type, and trait.  The tag will indicate if the column is part of a
primary key, a foreign key, or a unique index.  The trait will indicate if the
column is generated, has a default value, or is nullable.

We use :ref:`markup_subclasses` defined in module ``gvdot.markup`` to build the
Graphviz HTML.

.. code:: python

    from gvdot.markup import TR, TD, Font, HR, Bold
    from gvdot.markup import Table as HtmlTable  # Avoid name conflict

    def table_markup(table:Table) -> Markup:

        html_table = HtmlTable(
            cellspacing=0, cellborder=0, border=1, bgcolor="#ecebea")

        html_table.add(TR(
            TD(Font(Bold(table.name), point_size=13, color="#ec8"),
            colspan=4, bgcolor="#544")))

        html_table.add(HR())  # A horizontal rule to sharpen the separation.

        for col in table.columns.values():

            col_fk = any(col in fk.from_cols for fk in table.references)
            tag, tag_color = ((Bold("PK"), "#0f766e") if col.pk else
                              (Bold("FK"), "#9333ea") if col_fk else
                              (Bold("U"), "#c2700c") if col.unique else
                              (" ", "black"))

            trait, trait_color = (
                (Bold("G"),"#be185d") if col.generated else
                (Bold("D"),"#0284c7") if col.default else
                (Bold("?"),"#4f46e5") if col.nullable else
                (" ","black"))

            html_table.add(TR(
                TD(Font(tag, color=tag_color, point_size=8), align="left"),
                TD(Font(col.name + " ", point_size=10), align="left"),
                TD(Font(col.type, point_size=8, color="#338"), align="left"),
                TD(Font(trait, point_size=8, color=trait_color))))

        return Font(html_table, face="sans-serif")


The type and parameter hints of ``gvdot.markup`` made creating the above easy
and almost entirely error free — a very different experience than trying
to generate that HTML directly.

We also didn't need to worry about escaping.  The code above incorporates table
names, column names, and types into the markup, relying on ``gvdot.markup`` to
escape as needed.  While in this case there were no data-driven attribute
values, ``gvdot.markup`` escapes those as well.

Here is the label for table ``section``:

.. code:: python

    dot = Dot().node_default(shape="plain")
    dot.node(1, label=table_markup(registration_schema[fold_name('section')]))
    dot.show()

.. figure:: _static/examples/sqlite-node.svg
    :align: center
    :alt: HTML table label for the database table named section

Theme
-----

As mentioned earlier, we use edges to depict foreign keys.  Because the
referenced table is often viewed as a parent of the child referencing table,
those edges will be from referenced to referencing table.

The edges must communicate four things about a foreign key:

.. rst-class:: compact-nice-list

    1. The referencing table,
    2. The referenced table,
    3. Whether or not the foreign key is identifying, and
    4. Whether or not the foreign key is optional with respect to the child.

We define a theme for our schema diagram to address all four with edge roles:

.. list-table::
    :header-rows: 1

    * - Role Name
      - Style
      - Arrowtail
      - Assigned If
    * - identifying
      - solid
      - —
      - ``fk.identifying() is True``
    * - nonidentifying
      - dashed
      - —
      - ``fk.identifying() is False``
    * - mandatory
      - —
      - normal
      - ``fk.mandatory() is True``
    * - optional
      - —
      - onormal
      - ``fk.mandatory() is False``


Every edge will be assigned two roles:

.. rst-class:: compact-nice-list

    * one of "identifying" and "nonidentifying", and
    * one of "mandatory" and "optional".

Since every edge will have an arrowtail, (1) and (2) will be addressed by
apparent directionality.  (Assigning to arrowtail places a shape on the
referenced table end.)  The visual distinction between "identifying" and
"nonidentifying" addresses (3).  Similarly, the orthogonal visual distinction
between "mandatory" and "optional" addresses (4).

The rest of the theme is straightforward.

.. code:: python

    schema_theme = Dot()
    schema_theme.graph(nodesep=0.5, layout="dot")
    schema_theme.node_default(shape="plain")
    schema_theme.edge_default(dir="both", len=2.5, penwidth=2.0, color="#544")
    schema_theme.edge_default(arrowhead="none")
    schema_theme.edge_role("identifying", style="solid")
    schema_theme.edge_role("nonidentifying", style="dashed")
    schema_theme.edge_role("mandatory", arrowtail="normal")
    schema_theme.edge_role("optional", arrowtail="onormal")
    schema_theme.graph_role("group", cluster=True, peripheries=0)

Dot Object Generator
--------------------

Now comes the easiest part: writing the Dot object generator.  Optional
parameter ``table_groups`` allows the caller to specify that tables should be placed
together in the diagram.

.. code:: python

    def schema_diagram(schema:Schema,
                       table_groups:list[tuple[str,...]]=[]) -> Dot:

        dot = Dot(directed=True, multigraph=True).use_theme(schema_theme)

        for group in table_groups:
            block = dot.subgraph().graph(role="group")
            for name in group:
                table = schema[fold_name(name)]
                block.node(table.name)

        for table in schema.values():
            dot.node(table.name, label=table_markup(table))

        for table in schema.values():
            for fk in table.references:
                dot.edge(fk.to_table.name, table.name, role=(
                    ("mandatory" if fk.mandatory() else "optional"),
                    ("identifying" if fk.identifying() else "nonidentifying")))

        return dot

Result
------

Let's see what the registration schema looks like.

.. code:: python

    diagram = schema_diagram(registration_schema)
    diagram.show(size="7,7")

.. figure:: _static/examples/sqlite-schema-default.svg
    :align: center
    :scale: 79%
    :alt: Course registration schema without table groups

|br| While that's not bad for a first look, the structure might be clearer if
we grouped tables that have strong logical connections.

.. code:: python

    diagram = schema_diagram(registration_schema, table_groups=[
         ('person', 'instructor', 'student'),
         ('class', 'section'),
         ('course', 'prerequisite'),
    ])
    diagram.show(size="7,7")

.. figure:: _static/examples/sqlite-schema.svg
    :align: center
    :scale: 90%
    :alt: Course registration schema showing tables, columns, and foreign keys

|br| You can run the SQLite Schema Diagrammer example yourself by downloading
the `notebook from GitHub
<https://github.com/escreven/gvdot/blob/main/examples/sqlite-schema.ipynb>`_.
The sample `registration database
<https://github.com/escreven/gvdot/tree/main/examples>`_ must be placed in the
same directory as the notebook.

See Also
--------

Package `sqlitesqd <https://github.com/escreven/sqlitesd>`_ is a more
sophisticated, stylable SQLite schema diagrammer with a command line interface
and an API.  It can be `installed from PyPI
<https://pypi.org/project/sqlitesd/>`_.