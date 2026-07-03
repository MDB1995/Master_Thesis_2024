
% %% Plot result
time = out.tout;
p_n_1 = out.true_states_quad1(:,1:3);
p_n_2 = out.true_states_quad2(:,1:3);
p_n_3 = out.true_states_quad3(:,1:3);
q1 = out.true_states_quad1(:,7:10);
q2 = out.true_states_quad2(:,7:10);
q3 = out.true_states_quad3(:,7:10);

% time = simOut.tout;
% p_n_1 = simOut.true_states_quad1(:,1:3);
% p_n_2 = simOut.true_states_quad2(:,1:3);
% p_n_3 = simOut.true_states_quad3(:,1:3);
% q1 = simOut.true_states_quad1(:,7:10);
% q2 = simOut.true_states_quad2(:,7:10);
% q3 = simOut.true_states_quad3(:,7:10);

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
quad_vis_gap = 40;
p_n_gap = 200;

fileID = fopen("quad_1.txt",'w');
fprintf(fileID,"%f,%f,%f %f,%f,%f,%f\n",[p_n_1(1:quad_vis_gap:end,:) q1(1:quad_vis_gap:end,:)]');
fileID = fopen("p_n_1.txt",'w');
fprintf(fileID,"%f,%f,%f\n",[p_n_1(1:p_n_gap:end,1),p_n_1(1:p_n_gap:end,2),p_n_1(1:p_n_gap :end,3)]');

fileID = fopen("quad_2.txt",'w');
fprintf(fileID,"%f,%f,%f %f,%f,%f,%f\n",[p_n_2(1:quad_vis_gap:end,:) q2(1:quad_vis_gap:end,:)]');
fileID = fopen("p_n_2.txt",'w');
fprintf(fileID,"%f,%f,%f\n",[p_n_2(1:p_n_gap :end,1),p_n_2(1:p_n_gap :end,2),p_n_2(1:p_n_gap:end,3)]');

fileID = fopen("quad_3.txt",'w');
fprintf(fileID,"%f,%f,%f %f,%f,%f,%f\n",[p_n_3(1:quad_vis_gap:end,:) q3(1:quad_vis_gap:end,:)]');
fileID = fopen("p_n_3.txt",'w');
fprintf(fileID,"%f,%f,%f\n",[p_n_3(1:p_n_gap:end,1),p_n_3(1:p_n_gap:end,2),p_n_3(1:p_n_gap:end,3)]');