def process(d):
    r=[]
    for x in d:
        if x>10:
            y=x*2
            r.append(y)
    return r


class U:
    def __init__(self,n):
        self.n=n

    def p(self,data):
        print(process(data))
