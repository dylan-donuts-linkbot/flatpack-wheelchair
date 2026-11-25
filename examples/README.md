# Example output

- `adult-420-everyday/` — full output for `presets/adult-420-everyday.json`, generated with `--both-kits`, so the DXFs include both caster kits and the options.
- `adult-420-offroad/` — report, side view and STL for the offroad preset. The cut files are the same as above; only the assembly differs.

Regenerate with:

    python -m flatpack_wheelchair generate presets/adult-420-everyday.json examples/adult-420-everyday --both-kits
