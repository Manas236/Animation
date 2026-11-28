"""Reviewed in-tree scene extensions. Jobs can select a name, never a module."""
def growth(draw,box,token,progress,color,values=None):
    values=values or [1.31**k for k in range(7)]
    draw.line(box((50,325,310,325)),fill=color,width=2)
    for k in range(7):
        height=92*values[k]/max(values)*min(1,max(0,progress*8-k))
        if height:
            x=62+k*38
            draw.rectangle(box((x,325-height,x+17,325)),fill=color)
            token(x+8,325-height,5,k)

EXTENSIONS={'growth':growth}
