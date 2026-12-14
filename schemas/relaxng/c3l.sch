<?xml version="1.0" encoding="UTF-8"?>
<!--
  C3L record rules that RELAX NG and XSD 1.0 cannot state. Schematron (ISO/IEC 19757-3).
  WPTK, MIT license. Spec: https://wptk.github.io/C3L/spec/

  Poor 1 to 70, Fair 71 to 140, Average 141 to 210, Good 211 to 280, Excellent 281 to 350.
  Run it after the RELAX NG schema accepts the document, so score is a valid integer.
-->
<sch:schema xmlns:sch="http://purl.oclc.org/dsdl/schematron" queryBinding="xslt">
  <sch:ns prefix="c3l" uri="https://wptk.github.io/C3L/ns/1.0"/>

  <sch:pattern id="band-agrees-with-score">
    <sch:rule context="c3l:record[c3l:band]">
      <sch:assert test="(c3l:band = 'Poor'      and c3l:score &gt;= 1   and c3l:score &lt;= 70)
                     or (c3l:band = 'Fair'      and c3l:score &gt;= 71  and c3l:score &lt;= 140)
                     or (c3l:band = 'Average'   and c3l:score &gt;= 141 and c3l:score &lt;= 210)
                     or (c3l:band = 'Good'      and c3l:score &gt;= 211 and c3l:score &lt;= 280)
                     or (c3l:band = 'Excellent' and c3l:score &gt;= 281 and c3l:score &lt;= 350)">
        The band <sch:value-of select="c3l:band"/> does not contain the score <sch:value-of select="c3l:score"/>.
      </sch:assert>
    </sch:rule>
  </sch:pattern>

  <sch:pattern id="serialized-equals-score">
    <sch:rule context="c3l:record[c3l:serialized]">
      <sch:assert test="c3l:serialized = concat(c3l:score, '/350')">
        The serialized form <sch:value-of select="c3l:serialized"/> is not the score <sch:value-of select="c3l:score"/> over 350.
      </sch:assert>
    </sch:rule>
  </sch:pattern>
</sch:schema>
