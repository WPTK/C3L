# Replays classic/_vectors/*.tsv against c3l.ex.
# Usage: elixir vectors.exs <vectors directory>
# Prints the count of vectors replayed and exits with status 1 on any mismatch.
Code.require_file("c3l.ex", __DIR__)

defmodule Vectors do
  def rows(dir, name) do
    Path.join(dir, name <> ".tsv")
    |> File.read!()
    |> String.split("\n", trim: true)
    |> Enum.map(&String.split(&1, "\t"))
  end

  # A JSON value of the vectors as an Elixir term: an integer, or a tuple that is not one.
  def value("int", text), do: String.to_integer(text)
  def value("other", text), do: {:json, text}

  # A comma-separated JSON token: an integer, or a term that is not one.
  def token(text) do
    case Integer.parse(text) do
      {n, ""} -> n
      _ -> {:json, text}
    end
  end

  # Does a result match the expected column? "ERR" means any error.
  def matches?({:error, _}, "ERR"), do: true
  def matches?({:ok, value}, expected) when is_integer(value), do: Integer.to_string(value) == expected
  def matches?({:ok, value}, expected) when is_binary(value), do: value == expected
  def matches?(_, _), do: false

  def validate([kind, text, valid]), do: C3L.valid?(value(kind, text)) == (valid == "1")
  def band([score, name]), do: matches?(C3L.band(String.to_integer(score)), name)

  def parse(["x" <> hex, expected]),
    do: matches?(C3L.parse(Base.decode16!(hex, case: :lower)), expected)

  def serialize([kind, text, expected]), do: matches?(C3L.serialize(value(kind, text)), expected)

  def aggregate([tokens, expected]) do
    scores = if tokens == "-", do: [], else: tokens |> String.split(",") |> Enum.map(&token/1)
    matches?(C3L.aggregate(scores), expected)
  end

  def from_scale([_value, _max, vu, vp, mu, mp, expected]) do
    [vu, vp, mu, mp] = Enum.map([vu, vp, mu, mp], &String.to_integer/1)
    matches?(C3L.from_scale(vu, vp, mu, mp), expected)
  end

  def rounded([score, half, quarter, tenths, hundred, half_text, quarter_text, ten_text]) do
    w = String.to_integer(score)
    {:ok, h} = C3L.half_steps(w)
    {:ok, q} = C3L.quarter_steps(w)
    {:ok, t} = C3L.tenths(w)
    {:ok, c} = C3L.hundred_point(w)

    h == String.to_integer(half) and q == String.to_integer(quarter) and
      t == String.to_integer(tenths) and c == String.to_integer(hundred) and
      C3L.half_text(h) == half_text and C3L.quarter_text(q) == quarter_text and
      C3L.ten_text(t) == ten_text
  end
end

dir =
  case System.argv() do
    [dir] -> dir
    _ -> IO.puts(:stderr, "usage: elixir vectors.exs <vectors directory>") && System.halt(2)
  end

groups = [
  {"validate", &Vectors.validate/1},
  {"band", &Vectors.band/1},
  {"parse", &Vectors.parse/1},
  {"serialize", &Vectors.serialize/1},
  {"aggregate", &Vectors.aggregate/1},
  {"from_scale", &Vectors.from_scale/1},
  {"rounded", &Vectors.rounded/1}
]

results =
  for {name, fun} <- groups do
    rows = Vectors.rows(dir, name)
    failed = Enum.reject(rows, fun)
    for row <- Enum.take(failed, 10), do: IO.puts("FAIL #{name}: #{inspect(row)}")
    IO.puts("#{name}: #{length(rows) - length(failed)}/#{length(rows)} passed")
    {length(rows), length(failed)}
  end

replayed = results |> Enum.map(&elem(&1, 0)) |> Enum.sum()
failed = results |> Enum.map(&elem(&1, 1)) |> Enum.sum()
IO.puts("c3l elixir: #{replayed} vectors replayed, #{failed} failed")
System.halt(if failed == 0, do: 0, else: 1)
