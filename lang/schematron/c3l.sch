<?xml version="1.0" encoding="UTF-8"?>
<!--
  C3L, a 350-point rating scale, in ISO Schematron. Maintained by WPTK, MIT license.
  Spec: https://wptk.github.io/C3L/spec/

  Rules for an XML rating document. They enforce the range of a score, the
  pattern of the serialized form, that the serialized form equals the score, the
  band names, that the band agrees with the score, and the shape of the record.
  The rules use XPath 1.0 only, so a regular expression is written as string
  tests: digits only, no leading zero, at most three digits, 1 to 350.
-->
<schema xmlns="http://purl.oclc.org/dsdl/schematron" queryBinding="xslt">
  <title>C3L rating</title>
  <ns prefix="c3l" uri="https://wptk.github.io/C3L/schematron/"/>

  <!-- A score is an integer from 1 to 350. -->
  <pattern id="score">
    <rule context="c3l:score">
      <assert test="string-length(.) &gt;= 1 and string-length(.) &lt;= 3 and translate(., '0123456789', '') = ''">
        A score is one to three ASCII digits.
      </assert>
      <assert test="substring(., 1, 1) != '0'">A score does not start with 0.</assert>
      <assert test="number(.) &gt;= 1 and number(.) &lt;= 350">A score is from 1 to 350.</assert>
    </rule>
  </pattern>

  <!-- A serialized score is "N/350" with N from 1 to 350, no whitespace. -->
  <pattern id="serialized">
    <rule context="c3l:serialized">
      <assert test="substring-after(., '/') = '350'">The denominator is exactly 350.</assert>
      <assert test="not(contains(substring-after(., '/'), '/'))">There is exactly one slash.</assert>
      <assert test="string-length(substring-before(., '/')) &gt;= 1 and string-length(substring-before(., '/')) &lt;= 3 and translate(substring-before(., '/'), '0123456789', '') = ''">
        The numerator is one to three ASCII digits.
      </assert>
      <assert test="substring(., 1, 1) != '0'">The numerator does not start with 0.</assert>
      <assert test="number(substring-before(., '/')) &gt;= 1 and number(substring-before(., '/')) &lt;= 350">
        The numerator is from 1 to 350.
      </assert>
      <assert test=". = concat(../c3l:score, '/350')">The serialized form equals the score.</assert>
    </rule>
  </pattern>

  <!-- Poor is 1 to 70, Fair 71 to 140, Average 141 to 210, Good 211 to 280, Excellent 281 to 350. -->
  <pattern id="band">
    <rule context="c3l:band">
      <assert test=". = 'Poor' or . = 'Fair' or . = 'Average' or . = 'Good' or . = 'Excellent'">
        The band is Poor, Fair, Average, Good or Excellent.
      </assert>
      <assert test="(. = 'Poor' and ../c3l:score &gt;= 1 and ../c3l:score &lt;= 70)
                 or (. = 'Fair' and ../c3l:score &gt;= 71 and ../c3l:score &lt;= 140)
                 or (. = 'Average' and ../c3l:score &gt;= 141 and ../c3l:score &lt;= 210)
                 or (. = 'Good' and ../c3l:score &gt;= 211 and ../c3l:score &lt;= 280)
                 or (. = 'Excellent' and ../c3l:score &gt;= 281 and ../c3l:score &lt;= 350)">
        The band agrees with the score.
      </assert>
    </rule>
  </pattern>

  <pattern id="record">
    <rule context="c3l:rating">
      <assert test="count(c3l:title) = 1 and string-length(c3l:title) &gt;= 1">A rating has exactly one non-empty title.</assert>
      <assert test="count(c3l:score) = 1">A rating has exactly one score.</assert>
      <assert test="count(c3l:serialized) &lt;= 1 and count(c3l:band) &lt;= 1">A rating has at most one serialized form and one band.</assert>
      <assert test="count(*[not(self::c3l:title or self::c3l:score or self::c3l:serialized or self::c3l:band or self::c3l:author or self::c3l:date or self::c3l:review)]) = 0">
        A rating has only title, score, serialized, band, author, date and review elements.
      </assert>
    </rule>
    <rule context="c3l:author">
      <assert test="string-length(.) &gt;= 1">An author is not empty.</assert>
    </rule>
    <!-- A date is YYYY-MM-DD. -->
    <rule context="c3l:date">
      <assert test="translate(., '0123456789', 'NNNNNNNNNN') = 'NNNN-NN-NN'">A date is written YYYY-MM-DD.</assert>
    </rule>
  </pattern>
</schema>
