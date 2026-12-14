\version "2.24.0"
\header {
  title = "267/350"
  subtitle = "Good"
  composer = "WPTK"
  tagline = ""
}
\score {
  <<
    \new Voice = "melody" {
      \clef treble
      \time 4/4
      g'1\f
    }
    \new Lyrics \lyricsto "melody" {
      "267/350"
    }
  >>
  \layout { }
  \midi { }
}
