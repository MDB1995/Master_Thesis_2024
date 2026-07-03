function R = E2R(E)
    R1 = [1 0 0;0 cos(E(1)) -sin(E(1));0 sin(E(1)) cos(E(1))];
    R2 = [cos(E(2)) 0 sin(E(2));0 1 0;-sin(E(2)) 0 cos(E(2))];
    R3 = [cos(E(3)) -sin(E(3)) 0;sin(E(3)) cos(E(3)) 0;0 0 1];
    R = R3*R2*R1;
end