function a = q2E(b)
    phi = atan2(2*(b(1)*b(2)+b(3)*b(4)),b(1)^2+b(4)^2-b(2)^2-b(3)^2);
    theta = asin(2*(b(1)*b(3)-b(2)*b(4)));
    psi = atan2(2*(b(1)*b(4)+b(2)*b(3)),b(1)^2+b(2)^2-b(3)^2-b(4)^2);
    a = [phi;theta;psi];
end