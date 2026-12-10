// Workbench adaptations of Modern CV, Brilliant CV, Basic Resume, Neat CV,
// and Atlas (typst-templates). Upstream sources and licenses are in
// typst-template-references. The five layouts share the editable data model.
#let cv = json("resume.json")
#let style = (
  "modern-cv": (accent: rgb("#244b72"), name-size: 23pt, section-gap: 13pt, kind: "modern"),
  "brilliant-cv": (accent: rgb("#853c4b"), name-size: 24pt, section-gap: 14pt, kind: "brilliant"),
  "basic-resume": (accent: rgb("#202530"), name-size: 20pt, section-gap: 12pt, kind: "basic"),
  "neat-cv": (accent: rgb("#385b78"), name-size: 25pt, section-gap: 15pt, kind: "neat"),
  atlas: (accent: rgb("#245568"), name-size: 23pt, section-gap: 14pt, kind: "atlas"),
).at(cv.template)
#set page(paper: "a4", margin: (x: cv.margin * 1mm, y: 17mm))
#set text(font: ("Arial", "PingFang SC", "Noto Sans CJK SC", "Hiragino Sans GB"), size: cv.font * 1pt)
#set par(leading: cv.leading * 1em, justify: false)

#let contact(fill) = {
  if cv.contact.len() > 0 {
    v(6pt)
    text(size: 9.5pt, fill: fill, cv.contact.join("   ·   "))
  }
}
#let identity(fill) = {
  text(size: style.name-size, weight: "bold", fill: fill, cv.name)
  contact(fill)
}
#let header(fill) = {
  if cv.photo {
    grid(columns: (1fr, 26mm), gutter: 5mm,
      align(left + horizon, identity(fill)),
      image("photo.jpg", width: 26mm, height: 32mm, fit: "cover"),
    )
  } else if style.kind == "basic" { align(center, identity(fill)) }
  else { identity(fill) }
}

#if style.kind == "atlas" {
  block(fill: style.accent, width: 100%, inset: (x: 12pt, y: 10pt), header(white))
} else if style.kind == "neat" {
  block(fill: rgb("#edf3f8"), width: 100%, inset: 12pt, header(style.accent))
} else {
  header(style.accent)
  if style.kind == "modern" { v(4pt); line(length: 100%, stroke: 0.8pt + style.accent) }
}
#v(6pt)

#let section-title(title) = {
  let label = text(weight: "bold", fill: style.accent, size: 1.14em, title)
  if style.kind == "brilliant" {
    grid(columns: (auto, 1fr), gutter: 7pt, label, align(horizon, line(length: 100%, stroke: 0.6pt + style.accent)))
  } else if style.kind == "basic" {
    label
    v(2pt)
    line(length: 100%, stroke: 0.5pt + style.accent)
  } else if style.kind == "neat" {
    block(fill: rgb("#edf3f8"), inset: (x: 7pt, y: 3pt), width: 100%, label)
  } else { label }
}
#for section in cv.sections {
  if section.title != "" {
    v(style.section-gap)
    block(below: 5pt, sticky: true, section-title(section.title))
  }
  for item in section.items {
    if item.date != "" {
      block(width: 100%, below: cv.gap * 1pt, sticky: true,
        grid(columns: (1fr, auto), gutter: 12pt,
          text(weight: "semibold", item.text),
          align(right, text(size: 0.88em, fill: rgb("#4b5969"), item.date)),
        )
      )
    } else {
      block(width: 100%, below: cv.gap * 1pt, par(item.text))
    }
  }
}
