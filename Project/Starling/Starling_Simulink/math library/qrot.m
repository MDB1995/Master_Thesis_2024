function a = qprod(b,c)
        a = q2v(qprod(b,qprod(v2q(c),qconj(b)))); 
end
