"""Positive controls for the one-token readout, independent of date reasoning."""

from exploratory.notice_lm import digest, load_model, margin


def main(path):
    llm = load_model(path)
    for letter in "AB":
        prompt = (
            "<|im_start|>system\nAnswer with A or B only.<|im_end|>\n"
            f"<|im_start|>user\nRepeat exactly this letter: {letter}<|im_end|>\n"
            "<|im_start|>assistant\n"
        )
        n, d = margin(llm, prompt, False)
        print(letter, digest(prompt), n, d)


if __name__ == "__main__":
    import sys

    main(sys.argv[1])
