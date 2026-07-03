function a = qprod(b,c)
        a = [b(1)*c(1)-dot(b(2:4),c(2:4));b(1)*c(2:4)+c(1)*b(2:4)+cross(b(2:4),c(2:4))]; 
end
