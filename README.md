# The Full Cup of Attention

**Who Looks from Pain at the One Who Looks at Pain**

Maksim Barziankou (MxBv) · The Urgrund Laboratheory  
Navigational Cybernetics 2.5 · Poznań · 2026  
research@petronus.eu  

![A man with closed eyes holds a steaming cup in both hands. Pink petals fall around him against a dark background.](cover.png)

A cup of tea turns out to be too hot, and the hand puts it down before the pain comes. The essay asks whether pain lives in identity, or whether identity can know about pain without being where it hurts. The formal part then says how one action can be admissible from one viewpoint and vetoed from another, what a muffled channel takes away and what it leaves in force, and why a zone that every layer admits is not yet a corridor. The limits of the work stand in its first section, before the argument.

The work builds on [Individual Viability Does Not Compose](https://petronus.eu/blog/individual-viability-does-not-compose/) and [What Happened to Mary After All?](https://petronus.eu/blog/what-happened-to-mary-after-all/). It is also published at [petronus.eu](https://petronus.eu/blog/the-full-cup-of-attention/).

## Read

| File | Contents |
|---|---|
| [Text](the-full-cup-of-attention.md) | The exact English text, the essay and the formal part |
| [HTML rendering](The-Full-Cup-of-Attention.html) | The same text as one self-contained page |
| [Example](companion/README.md) | The program of the finite example in §7 and its recorded output |
| [Checksums](SHA256SUMS) | SHA-256 of the text, the HTML rendering, the cover and every file of the example |
| [Public key](PETRONUS-Research-public-key.asc) | PETRONUS Research public key |

## Verify

```sh
gpg --import PETRONUS-Research-public-key.asc
gpg --verify SHA256SUMS.sig SHA256SUMS
sha256sum -c SHA256SUMS
ots verify SHA256SUMS.ots
```

The text and the HTML rendering also carry their own detached signatures. The primary fingerprint of the signing key is `9E80 3F80 37EE 98E5 846C E38B 0C7F 9CBB 6D54 185D`. The file `.gitattributes` keeps every file byte for byte on checkout, so the signatures verify on any platform.

## Licence

The text and the cover are licensed under [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). The example program is supplied under the [MIT licence](companion/LICENSE-MIT.txt). The module `relational.py` is an unchanged copy from the public [ΔE repository](https://github.com/petronushowcore-mx/NC25-Delta-E) and keeps its own [MIT licence](companion/deltae-124d9c1/LICENSE).
