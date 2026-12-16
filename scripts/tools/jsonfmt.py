"""Write JSON the way the source/src/data files are formatted (Prettier style):
2-space indent, objects always expanded, arrays of scalars kept on one line
when that line fits in 80 columns."""
import json


def dumps(obj, ensure_ascii=True):
    def enc(v):
        return json.dumps(v, ensure_ascii=ensure_ascii)

    def walk(v, ind, prefix_len):
        pad = "  " * ind
        if isinstance(v, dict):
            if not v:
                return "{}"
            items = []
            for k, x in v.items():
                key = enc(k) + ": "
                items.append(pad + "  " + key + walk(x, ind + 1, len(pad) + 2 + len(key)))
            return "{\n" + ",\n".join(items) + "\n" + pad + "}"
        if isinstance(v, list):
            if not v:
                return "[]"
            if all(not isinstance(x, (dict, list)) for x in v):
                one = "[" + ", ".join(enc(x) for x in v) + "]"
                if prefix_len + len(one) + 1 <= 80:
                    return one
            return "[\n" + ",\n".join(pad + "  " + walk(x, ind + 1, len(pad) + 2) for x in v) + "\n" + pad + "]"
        return enc(v)

    return walk(obj, 0, 0) + "\n"
