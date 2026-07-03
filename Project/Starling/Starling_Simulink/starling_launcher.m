clear
% close all
clc
addpath("math library/");
%% Configure simulation properties
%Start time
t_0 = 0;
%Stop time
t_end = 150;
%Solver type
%Solver
%Step size
t_step = 0.001;

%Unit vectors
e1 = [1 0 0]';
e2 = [0 1 0]';
e3 = [0 0 1]';



%% Configure model settings
%Gravitational acceleration
g = 9.81;
%Mass
m = 1.27;

% Blender
udp_port = [300,310,340];
blender_sample = 0.04;


%Inertia matrix
Jx = 0.0434;
Jy = 0.0434;
Jz = 0.0705;
J = diag([Jx Jy Jz]);


%Motor Mixing
C_T = 1.5e-5;
C_Q = 1.89981e-7;
l = 0.149352;
u_max = 600;
M = [C_T    C_T     C_T     C_T;
     0     -C_T*l   0       C_T*l;
     C_T*l  0      -C_T*l   0;
     C_Q   -C_Q     C_Q    -C_Q];

%Rotors
h = 0;
Ib = 4.0675e-5;
theta0 = 0.49;
theta1 = -0.33;
a0 = 5.7;
rho = 1.225;
r = 0.128016;
c0 = 0.027432;

pr = [l 0 -h;0 l -h;-l 0 -h;0 -l -h];
Q_m = [C_Q;-C_Q;C_Q;-C_Q];
D = diag([0.1 0.1 0]);

%% Initial conditions

p_n0 = zeros(3,1);
p_n0_2 = [1,1,0];
p_n0_3 = [1,-1,0];
% p_n0_3 = zeros(3,1);

v_n0 = zeros(3,1);
q_nb0 = [1;zeros(3,1)];
w_b_nb0 = zeros(3,1);

%% Guidance System Parameters
%Waypoints
% W = xlsread("wp.xlsx");
% W =     [1 -1 -1.5];
%     -1 -1 -1.5;
%      0  0 -1.0;
%      1  1 -1.5;
%     -1  1 -1.5];

%Trajectory
c1 = 1;
c2 = 1;
c3 = -1.5;
c4 = 0.25;
c5 = 0.5;

% 1 - Waypoint tracking, 0 - Trajectory tracking
waypoint_tracking = 1;

%% Control Systems Parameters
%Translational Controller gains
if waypoint_tracking == 1
    k_p = diag([1 1 1]);
    k_d = diag([2 2 2]);
else
    k_p = 5*diag([1 1 1]);
    k_d = diag([2 2 2]);
end
%Attitude Controller gains
alpha = 6;
k_w = 1;
k_f = 1;
k_z = 0;
k_wz = 0;

%% State estimation Parameters
%Initial estimates
hat_p_n0 = p_n0;
hat_p_n0_2 = p_n0_2;
hat_p_n0_3 = p_n0_3;

hat_v_n0 = zeros(3,1);
hat_q_nb0 = [1;zeros(3,1)];
hat_b_w0 = zeros(3,1);
Q0 = eye(3);
%Position and Velocity gains
k_x = 10;
k_v = 10;


%Attitude gains
k_1 = 10;
k_2 = 0.5;
k_3 = 0.5;

k_I = 0.1;

k_Q = 1;
k_vv = 5;




%% Run simulator
% simOut = sim('Starling.slx');
%simOut = sim('Starling_2020.slx');

% %% Plot result
% time = out.tout;
% p_n_1 = out.true_states_quad1(:,1:3);
% p_n_2 = out.true_states_quad2(:,1:3);
% p_n_3 = out.true_states_quad3(:,1:3);
% q1 = out.true_states(:,7:10);
% q2 = out.true_states(:,7:10);
% q3 = out.true_states(:,7:10);

% mission_time = time(end);
% fprintf("Total mission duration: %f\n",mission_time);
% 
% figure()
% hold on;
% axis equal;
% plot3(p_n(:,1),-p_n(:,2),-p_n(:,3))
% if waypoint_tracking == 1
%     plot3(W(:,1),-W(:,2),-W(:,3))
% else
%     plot3(c1*cos(c2*time),-c1*sin(c2*time),-(c3-c4*sin(c5*time)))
% end
% %% Export result to Blender
% fileID = fopen("quad_1.txt",'w');
% fprintf(fileID,"%f,%f,%f %f,%f,%f,%f\n",[p_n1(1:40:end,:) q1(1:40:end,:)]');
% fileID = fopen("trajectory.txt",'w');
% fprintf(fileID,"%f,%f,%f\n",[c1*cos(c2*time(1:40:end)),c1*sin(c2*time(1:40:end)),(c3-c4*sin(c5*time(1:40:end)))]');
% fileID = fopen("waypoint.txt",'w');
% fprintf(fileID,"%f,%f,%f\n",[W(:,1),W(:,2),W(:,3)]');
% fileID = fopen("p_n_1.txt",'w');
% fprintf(fileID,"%f,%f,%f\n",[p_n(1:40:end,1),p_n(1:40:end,2),p_n(1:40:end,3)]');