def norm(s):
    return ''.join(c for c in s.casefold() if c.isalnum())

def strict(row,key):
    return (row['id'][0]!='S' and row['finish']=='stop' and bool(norm(row['final'])) and
            norm(row['final']) in {norm(x) for x in key[row['id']]})

def gate(counts,harm,integrity):
    d=counts['D']['T']
    return (d>counts['A']['T'] and d>=max(counts[x]['T'] for x in ('B','E1','E2','E3'))+6
            and d>=counts['C']['T'] and not harm and integrity)

