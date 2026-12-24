from subs.asr import normalize, wer, words_from_tokens


def test_words_from_tokens_merges_bpe_and_offsets():
    w = words_from_tokens([" XIN", " CHÀ", "O", "▁BẠN"], [0.0, 0.5, 0.7, 1.2], offset=10)
    assert [x["w"] for x in w] == ["XIN", "CHÀO", "BẠN"]
    assert w[1]["start"] == 10.5 and abs(w[1]["end"] - 11.2) < 1e-9 and abs(w[2]["end"] - 11.4) < 1e-9


def test_words_empty_and_first_token_without_marker():
    assert words_from_tokens([], []) == []
    assert words_from_tokens(["A"], [1.0])[0]["w"] == "A"


def test_wer_ignores_case_punct():
    assert wer([("Xin chào, bạn!", "XIN CHÀO BẠN")]) == 0
    assert wer([("a b c d", "a x c")]) == 0.5
