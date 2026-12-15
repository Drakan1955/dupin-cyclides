# SPDX-License-Identifier: GPL-3.0-or-later
# Dupin Cyclides - Copyright (C) 2026 Drakan
#
# Traduzione italiana dell'interfaccia (bpy.app.translations).
#
# L'interfaccia è scritta in inglese. Le etichette brevi (LABELS) vengono registrate solo
# nel contesto proprio dell'addon "DupinCyclides": così le traduzioni di Blender per
# parole comuni come "Size" o "Ring" non prendono il posto delle nostre, e le nostre non
# cambiano il resto dell'interfaccia di Blender. I suggerimenti (TOOLTIPS), frasi lunghe
# usate solo qui, vengono registrati anche nel contesto generale "*", da cui Blender li
# legge.

CTX = "DupinCyclides"

LABELS = {
    # menu e pannello
    "Dupin Cyclides": "Ciclidi di Dupin",
    "Dupin Cyclide": "Ciclide di Dupin",
    "Add Dupin Cyclide": "Aggiungi ciclide di Dupin",
    "Shape catalog": "Catalogo delle forme",
    "Catalog shape": "Forma del catalogo",
    "Select a Dupin cyclide to edit it": "Selezionare una ciclide di Dupin per modificarla",
    "Back to Object Mode": "Tornare in Object Mode",
    "to change the parameters": "per cambiare i parametri",
    "Shape": "Forma",
    "Mesh": "Mesh",
    "Math values": "Valori matematici",
    "Circle radii: %.4f and %.4f": "Raggi dei cerchi: %.4f e %.4f",
    "%d vertices, %d faces": "%d vertici, %d facce",
    "Two shells touching": "Due gusci che si toccano",
    "at the tips: not manifold,": "nelle punte: non manifold,",
    "fragile for 3D printing": "fragili per la stampa 3D",
    "The inner part is hidden": "La parte interna è nascosta",
    "inside the outer one": "dentro quella esterna",
    "Freeze": "Congela",
    "Cut": "Taglio",
    "Cut rotation": "Rotazione del taglio",
    "Cut: one closed shell": "Taglio: un solo guscio chiuso",
    "Sliced Apple": "Mela tagliata",
    # proprietà
    "Type": "Tipo",
    "Size": "Dimensione",
    "Thickness": "Spessore",
    "Asymmetry": "Asimmetria",
    "Parts": "Parti",
    "Ring segments": "Segmenti dell'anello",
    "Tube segments": "Segmenti del tubo",
    "Even spacing": "Spaziatura uniforme",
    "Shade smooth": "Ombreggiatura liscia",
    # voci dei menu a tendina
    "Ring": "Anello",
    "Horn": "Corno",
    "Spindle": "Fuso",
    "Main": "Principale",
    "Second": "Seconda",
    "Both": "Entrambe",
    # catalogo
    "Smooth Ring": "Anello morbido",
    "Seashell": "Conchiglia",
    "Pebble Ring": "Anello a ciottolo",
    "Bangle": "Bracciale",
    "Twin Horns": "Corni gemelli",
    "Cornucopia": "Cornucopia",
    "Crescent": "Mezzaluna",
    "Apple": "Mela",
    "Lemon": "Limone",
    "Lopsided Apple": "Mela storta",
    # messaggi
    "Switch to Object Mode to change the cyclide":
        "Passare in Object Mode per cambiare la ciclide",
    "The cyclide is now an ordinary mesh": "La ciclide ora è una mesh normale",
}

TOOLTIPS = {
    "Add a Dupin cyclide (ring, horn or spindle) that stays editable in the Sidebar":
        "Aggiunge una ciclide di Dupin (anello, corno o fuso) che resta modificabile "
        "nella barra laterale",
    "Give the active cyclide this shape from the catalog (location, materials and "
    "modifiers are kept). Without an active cyclide, a new one is added":
        "Da' alla ciclide attiva questa forma del catalogo (posizione, materiali e "
        "modificatori restano). Senza una ciclide attiva ne viene aggiunta una nuova",
    "Keep the mesh as it is and remove the cyclide parameters (it becomes an ordinary "
    "mesh)":
        "Mantiene la mesh com'è e toglie i parametri della ciclide (diventa una mesh "
        "normale)",
    "Kind of cyclide": "Tipo di ciclide",
    "Ring cyclide: a torus with one side thicker than the other":
        "Ciclide ad anello: un toro con un lato più grosso dell'altro",
    "Horn cyclide: two horns joined at two pointed tips":
        "Ciclide a corno: due corni uniti in due punte",
    "Spindle cyclide: an apple-like shape with an inner lemon-like part":
        "Ciclide a fuso: una forma a mela con una parte interna a forma di limone",
    "Overall radius, as the large radius of a torus (parameter a)":
        "Raggio generale, come il raggio maggiore di un toro (parametro a)",
    "How thick the tubes are. Every position is valid for the chosen type: for Spindle "
    "the tubes always overlap":
        "Quanto sono grossi i tubi. Ogni posizione è valida per il tipo scelto: nel fuso "
        "i tubi si sovrappongono sempre",
    "How much one side is thinner than the other (0 = symmetric, a torus for Ring)":
        "Quanto un lato è più sottile dell'altro (0 = simmetrica, un toro per l'anello)",
    "Which parts of a Horn or Spindle cyclide to build":
        "Quali parti costruire di una ciclide a corno o a fuso",
    "Horn: the large horn. Spindle: the outer part (apple)":
        "Corno: il corno grande. Fuso: la parte esterna (mela)",
    "Horn: the small horn. Spindle: the inner part (lemon)":
        "Corno: il corno piccolo. Fuso: la parte interna (limone)",
    "Both parts, as two closed shells touching at the two tips":
        "Entrambe le parti, come due gusci chiusi che si toccano nelle due punte",
    "Segments along the large circle": "Segmenti lungo il cerchio grande",
    "Segments around the tube": "Segmenti attorno al tubo",
    "Space the vertices at equal distances along the surface instead of equal angles":
        "Distribuisce i vertici a distanze uguali sulla superficie invece che ad angoli "
        "uguali",
    "Smooth shading of the faces": "Ombreggiatura liscia delle facce",
    "Spindle only: opening of a wedge cut out of the outer part, showing the inner part "
    "(0 = no cut). The result is one closed shell":
        "Solo fuso: apertura dello spicchio tolto dalla parte esterna, che mostra la parte "
        "interna (0 = nessun taglio). Il risultato è un solo guscio chiuso",
    "Spindle only: where the wedge is cut, around the axis through the two tips":
        "Solo fuso: dove viene tagliato lo spicchio, attorno all'asse che passa per le due "
        "punte",
}


def translations():
    """Dizionario per bpy.app.translations.register."""
    entries = {}
    for en, it in LABELS.items():
        entries[(CTX, en)] = it
    for en, it in TOOLTIPS.items():
        entries[(CTX, en)] = it
        entries[("*", en)] = it
    return {"it_IT": entries, "it": entries}
