defmodule C3L do
  @moduledoc """
  C3L, the 350-point rating scale.

  Every rounding is round half up in integer arithmetic:
  `round_half_up(a / b) = div(2a + b, 2b)`. An operation that can fail returns
  `{:ok, value}` or `{:error, reason}`; it never raises.
  """

  @min 1
  @max 350
  @bands ["Poor", "Fair", "Average", "Good", "Excellent"]

  def bands, do: @bands

  @doc "Round half up of a/b for a >= 0 and b > 0."
  def rhu(a, b), do: div(2 * a + b, 2 * b)

  def valid?(x), do: is_integer(x) and x >= @min and x <= @max

  def validate(x) do
    if valid?(x), do: {:ok, x}, else: {:error, :not_a_score}
  end

  @doc "Band number 1 (Poor) to 5 (Excellent): ceil(w / 70)."
  def band_number(w) do
    with {:ok, v} <- validate(w), do: {:ok, div(v + 69, 70)}
  end

  def band(w) do
    with {:ok, n} <- band_number(w), do: {:ok, Enum.at(@bands, n - 1)}
  end

  def serialize(w) do
    with {:ok, v} <- validate(w), do: {:ok, Integer.to_string(v) <> "/350"}
  end

  @doc """
  Strict parser over a binary: one "/", denominator exactly "350", numerator of
  1 to 3 ASCII digits without a leading zero, 1 to 350.
  """
  def parse(text) when is_binary(text) do
    case :binary.split(text, "/", [:global]) do
      [numerator, "350"] -> numerator(numerator)
      _ -> {:error, :bad_format}
    end
  end

  def parse(_), do: {:error, :not_a_string}

  defp numerator(<<first, rest::binary>>) when first in ?1..?9, do: digits(rest, first - ?0, 1)
  defp numerator(_), do: {:error, :bad_numerator}

  defp digits(<<>>, value, _count) when value <= @max, do: {:ok, value}
  defp digits(<<>>, _value, _count), do: {:error, :over_350}

  defp digits(<<d, rest::binary>>, value, count) when d in ?0..?9 and count < 3,
    do: digits(rest, value * 10 + (d - ?0), count + 1)

  defp digits(_, _, _), do: {:error, :bad_numerator}

  @doc "Mean of a non-empty list of scores, rounded half up."
  def aggregate([]), do: {:error, :empty}

  def aggregate(scores) when is_list(scores) do
    if Enum.all?(scores, &valid?/1),
      do: {:ok, rhu(Enum.sum(scores), length(scores))},
      else: {:error, :not_a_score}
  end

  def aggregate(_), do: {:error, :not_a_list}

  @doc """
  Value S = value_units / 10^value_places on a scale with maximum
  M = max_units / 10^max_places. W = max(1, round_half_up(350 * S / M)), for M > 0 and 0 <= S <= M.
  """
  def from_scale(value_units, value_places, max_units, max_places) do
    s = value_units * pow10(max_places)
    m = max_units * pow10(value_places)

    cond do
      max_units <= 0 -> {:error, :bad_maximum}
      value_units < 0 or s > m -> {:error, :outside_scale}
      true -> {:ok, max(@min, rhu(@max * s, m))}
    end
  end

  defp pow10(0), do: 1
  defp pow10(n) when n > 0, do: 10 * pow10(n - 1)

  @doc "The four rounded variants, in whole steps."
  def half_steps(w), do: steps(w, fn v -> rhu(2 * v, 70) end)
  def quarter_steps(w), do: steps(w, fn v -> v |> Kernel.*(4) |> rhu(70) |> max(1) |> min(20) end)
  def tenths(w), do: steps(w, fn v -> rhu(10 * v, 35) end)
  def hundred_point(w), do: steps(w, fn v -> rhu(2 * v, 7) end)

  defp steps(w, fun) do
    with {:ok, v} <- validate(w), do: {:ok, fun.(v)}
  end

  @doc "Steps as text: 5 half steps is \"2.5\", 17 quarter steps is \"4.25\", 76 tenths is \"7.6\"."
  def half_text(n), do: "#{div(n, 2)}.#{rem(n, 2) * 5}"
  def quarter_text(n), do: "#{div(n, 4)}.#{String.pad_leading(Integer.to_string(rem(n, 4) * 25), 2, "0")}"
  def ten_text(n), do: "#{div(n, 10)}.#{rem(n, 10)}"
end
