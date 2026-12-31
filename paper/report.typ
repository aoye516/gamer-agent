// Shared layout for both editions of the main paper.

#let ink = rgb("#1B2430")
#let link-blue = rgb("#27507F")
#let grey = rgb("#5B6673")

#let words = (
  en: (fig: "Figure", tab: "Table", app: "Appendix", abs: "Abstract"),
  zh: (fig: "图", tab: "表", app: "附录", abs: "摘要"),
)

#let latin = ("TeX Gyre Pagella", "Palatino", "Libertinus Serif")
#let han = ("Noto Serif CJK SC", "Noto Serif SC", "Songti SC")

#let edition = state("edition", "en")

// Figures are drawn once per language by adaptation.py.
#let plate(name, caption, float: true) = context {
  let suffix = if edition.get() == "zh" { ".zh-CN" } else { "" }
  [#figure(
      image("figures/" + name + suffix + ".svg", width: 100%),
      caption: caption,
      placement: if float { auto } else { none },
    ) #label("fig-" + name)]
}

#let rule(w) = table.hline(stroke: w + ink)

#let grid-table(name, caption, columns, align, header, ..rows, float: true, size: 9pt) = [
  #figure(
    {
      set text(size: size)
      set par(justify: false, first-line-indent: 0pt, leading: 0.5em)
      table(
        columns: columns, align: align, stroke: none,
        inset: (x: 5pt, y: 3.6pt),
        rule(0.9pt), table.header(..header.map(h => strong(h))), rule(0.5pt),
        ..rows, rule(0.9pt),
      )
    },
    kind: table, caption: caption,
    placement: if float { auto } else { none },
  ) #label("tab-" + name)
]

#let claims = counter("claims")
#let proposition(name, body) = {
  claims.step()
  block(width: 100%, inset: (left: 10pt, y: 2pt), stroke: (left: 1pt + link-blue), above: 1.1em, below: 1.1em)[
    #set par(first-line-indent: 0pt)
    #context if edition.get() == "zh" [*命题 #claims.display()*（#name）#h(0.2em)] else [*Proposition #claims.display()* (#name)*.* #h(0.4em)] #body
  ]
}
#let proof(body) = block(above: 0.9em, below: 1.1em)[
  #set par(first-line-indent: 0pt)
  #context if edition.get() == "zh" [*证明*] else [_Proof._] #h(0.4em) #body #h(1fr) $square.stroked$
]

#let references = {
  set text(font: latin, size: 9.2pt, lang: "en")
  set par(first-line-indent: 0pt, leading: 0.6em)
  bibliography("references.bib")
}

#let appendix(body) = {
  counter(heading).update(0)
  set heading(numbering: "A.1", supplement: context words.at(edition.get()).app)
  body
}

#let report(lang: "en", title: "", subtitle: "", authors: "", abstract: [], first: none, body) = {
  let w = words.at(lang)
  let zh = lang == "zh"
  set document(title: title + if zh { "：" } else { ": " } + subtitle, author: authors, date: none)
  set page(paper: "a4", margin: (x: 69.64pt, top: 72pt, bottom: 70pt), numbering: "1", number-align: center)
  set text(font: if zh { (..latin.map(f => (name: f, covers: "latin-in-cjk")), ..han) } else { latin }, size: if zh { 10.2pt } else { 10.6pt }, lang: lang, region: if zh { "cn" } else { "us" }, fill: ink)
  show math.equation: set text(font: ("DejaVu Math TeX Gyre", "TeX Gyre Pagella Math", "New Computer Modern Math"))
  set par(justify: true, leading: if zh { 0.82em } else { 0.64em }, spacing: if zh { 0.95em } else { 0.95em }, first-line-indent: if zh { (amount: 2em, all: true) } else { 0pt })
  set heading(numbering: "1.1")
  show heading: set block(sticky: true)
  show heading: it => {
    set par(first-line-indent: 0pt, justify: false)
    set text(weight: "bold", size: (13.2pt, 11.2pt, 10.6pt).at(it.level - 1))
    let number = if it.numbering != none { counter(heading).display(it.numbering) + h(0.7em) }
    block(above: if it.level == 1 { 1.7em } else { 1.35em }, below: if zh { 0.95em } else { 0.75em }, sticky: true, number + it.body)
  }
  set list(indent: 0pt, body-indent: 0.6em, spacing: if zh { 0.85em } else { 0.72em })
  set enum(indent: 0pt, body-indent: 0.6em, spacing: if zh { 0.85em } else { 0.72em })
  show list: set par(first-line-indent: 0pt)
  show enum: set par(first-line-indent: 0pt)
  show link: set text(fill: link-blue)
  show cite: set text(fill: link-blue)
  show ref: set text(fill: link-blue)
  show ref: it => {
    let to = it.element
    if zh and to != none and to.func() == heading and to.numbering == "1.1" {
      link(to.location(), [第 #numbering(to.numbering, ..counter(heading).at(to.location())) 节])
    } else { it }
  }
  show raw: set text(font: ("DejaVu Sans Mono", "Menlo"), size: 0.86em)
  set figure.caption(separator: [ | ])
  show figure.caption: it => {
    set text(size: if zh { 9pt } else { 9.3pt })
    set par(first-line-indent: 0pt, leading: if zh { 0.7em } else { 0.56em })
    align(left, block(width: 100%)[#strong[#it.supplement #context it.counter.display(it.numbering)]#it.separator#it.body])
  }
  show figure.where(kind: image): set figure(supplement: w.fig)
  show figure.where(kind: table): set figure(supplement: w.tab)
  show figure: set block(breakable: false)
  set figure(gap: 9pt)
  set place(clearance: 1.6em)
  set bibliography(title: none, style: "ieee")
  show regex("arXiv:\d{4}\.\d{5}"): it => link("https://arxiv.org/abs/" + it.text.slice(6), it)
  edition.update(lang)

  // Title block, ruled above and below.
  set par(first-line-indent: 0pt)
  line(length: 100%, stroke: 0.7pt + grey)
  v(9pt)
  align(center, {
    text(size: 17pt, weight: "bold", title)
    v(-3pt)
    text(size: 13.5pt, weight: "bold", subtitle)
    v(1pt)
    text(size: 10.5pt, authors)
    v(6pt)
    text(size: 11.5pt, weight: "bold", w.abs)
  })
  v(-1pt)
  abstract
  if first != none { v(6pt); first }
  set par(first-line-indent: if zh { (amount: 2em, all: true) } else { 0pt })
  body
}
