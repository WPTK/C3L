enum BandName { "Poor", "Fair", "Average", "Good", "Excellent" };

[Exposed=*]
interface C3LScore {
  constructor(any score);

  readonly attribute unsigned short value;
  readonly attribute BandName band;
  readonly attribute double halfStars;
  readonly attribute double quarterStars;
  readonly attribute double tenPoint;
  readonly attribute unsigned short hundredPoint;

  static C3LScore parse(DOMString input);
  static C3LScore aggregate(sequence<C3LScore> scores);
  static C3LScore fromScale(double value, double max);

  double toScale(double max);

  stringifier;
};
