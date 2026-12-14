% P2: band boundaries 70/71, 140/141, 210/211, 280/281, and 1, 350; 0 and 351 are not scores.
expect(1,1). expect(70,1). expect(71,2). expect(140,2). expect(141,3).
expect(210,3). expect(211,4). expect(280,4). expect(281,5). expect(350,5).
violation :- expect(W, B), not band(W, B).
violation :- score(0).
violation :- score(351).
:- not violation.
