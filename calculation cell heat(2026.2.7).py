
import math
import csv
import os
from ctREFPROP.ctREFPROP import REFPROPFunctionLibrary

refprop_path = 'C:\\Program Files (x86)\\REFPROP'
RP = REFPROPFunctionLibrary(refprop_path)
RP.SETPATHdll(refprop_path)
RP.SETUPdll(1, 'R410A.PPF', 'HMX.BNC', 'DEF')


# ----------------- 基础参数定义 -----------------

# 电芯参数
cell_width = 0.173  # 电芯宽度，单位：米, C1
cell_thickness = 0.071  # 电芯厚度，单位：米, E1
cell_height = 0.207  # 电芯高度，单位：米, G1
cell_segments = 10  # 分层数量，单位：无, I1
layer_thickness = cell_height / cell_segments  # 每层厚度，单位：米
cell_density = 2194  # 电芯密度，单位：kg/m³, M1
cell_specific_heat = 1100  # 电芯比热容，单位：J/kg°C, O1,调整了
cell_thermal_conductivity = 15  # 电芯高度方向热导率，单位：W/m*K, K1，调整了
cell_ambient_temperature = 24  # 电芯环境温度，单位：摄氏度, Q2
cell_initial_temperature = 24  # 电芯初始温度，单位：摄氏度, S2
cell_heat_capacity = cell_width * cell_thickness * cell_height * cell_density * cell_specific_heat  # 电芯固定热容
cell_width_gap = 0.00618  # 电芯宽度方向间距, I2
cell_thickness_gap = 0.002  # 电芯厚度方向间距, G2
cold_plate_vertical_heat_transfer_area = (cell_width + cell_width_gap) * (cell_thickness + cell_thickness_gap) # 定义冷板竖直传热截面积  C1: cell_width, I2: cell_width_gap, E1: cell_thickness, G2: cell_thickness_gap, E7
aerogel_thickness = 0.0005  # 气凝胶厚度，单位：米, u3
natural_convection_gap_thickness = cell_thickness_gap - aerogel_thickness # 定义电芯厚度方向自然对流间隙  G2: cell_thickness_gap, U3: aerogel_thickness, M7
natural_convection_gap_width = cell_width_gap # 定义电芯宽度方向自然对流间隙  I2: cell_width_gap, O7
single_segment_natural_convection_height = layer_thickness # 定义单段自然对流等效高度  G7: layer_thickness, Q7
total_heat_transfer_area_thickness_gap = cell_width * single_segment_natural_convection_height # 定义单段电芯厚度方向间隙总换热面积  C1: cell_width, Q7: single_segment_natural_convection_height, S7
total_heat_transfer_area_width_gap = cell_thickness * single_segment_natural_convection_height * 2 # 定义单段电芯宽度方向间隙总换热面积  E1: cell_thickness, Q7: single_segment_natural_convection_height, u7
single_segment_cell_heat_capacity = cell_width * cell_thickness * layer_thickness * cell_density * cell_specific_heat # 定义单段电芯热容  C1: cell_width, E1: cell_thickness, G7: layer_thickness, M1: cell_density, O1: cell_specific_heat, C8
thermal_resistance_between_adjacent_cell_nodes = layer_thickness / cold_plate_vertical_heat_transfer_area / cell_thermal_conductivity # 定义相邻电芯节点间电阻 G7: layer_thickness, C7: cell_vertical_heat_transfer_area, K1: cell_thermal_conductivity, G8（乘了系数）
cell_temperature_limit= 25# °C，冷却系统启动的温度阈值, C4
charge_current=100   #充电电流

# 冷却系统和冷板参数
g = 9.81  # 重力加速度，单位：m/s², u4
air_expansion_coeff = 0.003165272  # 空气膨胀系数，单位：1/K, s3
air_thermal_conductivity = 0.0266  # 空气热导率，单位：W/m*K, k3
air_density = 1.1305  # 空气密度，单位：kg/m³, m3
air_specific_heat = 1006.9  # 空气比热容，单位：J/kg*K, o3
air_viscosity = 1.89707e-5  # 空气动力粘度，单位：Pa*s, q3
pack_convection_coefficient = 10  # 集装箱自然对流换热系数，无单位, W1

# 冷板参数
full_speed_flow_rate = 500  # L/min 全速流量, I4
single_full_speed_flow_rate = 5  #  单个冷板冷却液流量  U5
low_speed_flow_rate = 283  # L/min 次级流量, K4
coolant_density = 1073.35  # 冷却液密度 kg/m³, E3
coolant_specific_heat_capacity = 3461  # 冷却液比热 J/kg*K,G3
cold_plate_total_thickness = 0.013  # 冷板总厚度，单位：米. C2
cold_plate_channel_thickness = 0.006  # 冷板流道厚度，单位：米, E2
epoxy_thickness = 0.001  # 环氧胶厚度，单位：米, K2
epoxy_thermal_conductivity = 1.5  # 环氧胶热导率，单位：W/m*K，m2
full_speed_resistance = 0.1  # 全速流量换热热阻，单位：K/W， S9
low_speed_resistance = 0.2  # 次级流量换热热阻，单位：K/W, S10
cold_plate_thermal_conductivity = 160  # 冷板热导率，单位：W/m*K, Q1
cold_plate_density = 2700  # 冷板密度，单位：kg/m³, S1
cold_plate_specific_heat = 1000  # 冷板比热容，单位：J/kg*K, u1
cold_plate_initial_temperature = 25  # 冷板初始温度，单位：摄氏度， U2
cold_plate_fin_thickness = 0.0002  # 冷板流道内锯齿形错列翅片厚度，单位：米, Q5
cold_plate_fin_spacing = 0.003  # 冷板流道内锯齿形错列翅片间距，单位：米, S5
equivalent_thermal_resistance_thickness = cold_plate_total_thickness / 2 - cold_plate_channel_thickness / 6  # 定义热阻等效冷板厚度, I7   
equivalent_heat_capacity_thickness = cold_plate_total_thickness - cold_plate_channel_thickness * 2 / 3  # 定义热容等效冷板厚度 ，K7 
total_water_volume = 0.34  # 循环水总量，单位：m³，K6
total_circulating_water_heat_capacity = total_water_volume * coolant_density * coolant_specific_heat_capacity # 定义循环水总热容，W7
average_power_absorbed_by_circulating_water_16min = total_circulating_water_heat_capacity * 1.6 / 960 # 定义16分钟循环水吸收平均功耗  Y7
equivalent_cold_plate_channel_height = cold_plate_channel_thickness - cold_plate_fin_thickness # 定义冷板内等效流道高度  Q8
equivalent_cold_plate_channel_width = cold_plate_fin_spacing - cold_plate_fin_thickness # 定义冷板内等效流道宽度  S8
thermal_resistance_between_cell_base_and_cold_plate = (0.5 * thermal_resistance_between_adjacent_cell_nodes + epoxy_thickness / (epoxy_thermal_conductivity * cold_plate_vertical_heat_transfer_area) + equivalent_thermal_resistance_thickness / (cold_plate_thermal_conductivity * cold_plate_vertical_heat_transfer_area))# 定义电芯底部与冷板间电阻 I8
hydraulic_diameter_of_cold_plate_channel = 2 * equivalent_cold_plate_channel_height * equivalent_cold_plate_channel_width / (equivalent_cold_plate_channel_height + equivalent_cold_plate_channel_width)
 # 定义冷板内流道等效水力直径  K8
coolant_thermal_conductivity = 0.366  # 冷却液热导率，单位：W/m*K  C3
coolant_dynamic_viscosity = 0.00394  # 冷却液动态粘度，单位：Pa*s  I3
prandtl_number_coolant = coolant_specific_heat_capacity * coolant_dynamic_viscosity / coolant_thermal_conductivity # 定义冷却液普朗特数  O8
fin_area_ratio = equivalent_cold_plate_channel_height * 2 / cold_plate_fin_spacing # 定义肋化面积比  C9
full_speed_coolant_velocity = 0.3  # 全速冷却液速度，单位：m/s  M4
equivalent_velocity_in_fin_channel_full_speed = full_speed_coolant_velocity * cold_plate_channel_thickness * cold_plate_fin_spacing / equivalent_cold_plate_channel_height / equivalent_cold_plate_channel_width # 定义全速下翅片流道内等效流速 e9
reynolds_number_in_fin_channel_full_speed = coolant_density * equivalent_velocity_in_fin_channel_full_speed * hydraulic_diameter_of_cold_plate_channel / coolant_dynamic_viscosity # 定义全速下翅片流道内的雷诺数 G9
f_factor_in_fin_channel_full_speed = 0.316 * reynolds_number_in_fin_channel_full_speed ** -0.25 # 定义全速下翅片流道内 f 因子  I9
secondary_speed_coolant_velocity = 0.173  # 次级冷却液流速，单位：m/s   O4
equivalent_velocity_in_fin_channel_secondary_speed = secondary_speed_coolant_velocity * cold_plate_channel_thickness * cold_plate_fin_spacing / equivalent_cold_plate_channel_height / equivalent_cold_plate_channel_width # 定义次级流速下翅片流道内等效流速 (m/s)  E10
reynolds_number_in_fin_channel_secondary_speed = coolant_density * equivalent_velocity_in_fin_channel_secondary_speed * hydraulic_diameter_of_cold_plate_channel / coolant_dynamic_viscosity # 定义次级流速下翅片流道内 Re 数  G10
nu_number_in_fin_channel_full_speed = ( 7.54 if reynolds_number_in_fin_channel_full_speed < 2300 else ((f_factor_in_fin_channel_full_speed/8.0)*(reynolds_number_in_fin_channel_full_speed-1000.0)*prandtl_number_coolant) / (1.0 + 12.7*((f_factor_in_fin_channel_full_speed/8.0)**0.5)*(prandtl_number_coolant**(2.0/3.0) - 1.0)) )
nu_number_in_fin_channel_secondary_speed = ( 7.54 if reynolds_number_in_fin_channel_secondary_speed < 2300 else ((f_factor_in_fin_channel_secondary_speed/8.0)*(reynolds_number_in_fin_channel_secondary_speed-1000.0)*prandtl_number_coolant) / (1.0 + 12.7*((f_factor_in_fin_channel_secondary_speed/8.0)**0.5)*(prandtl_number_coolant**(2.0/3.0) - 1.0)) )
equivalent_convective_heat_transfer_coefficient_full_speed = nu_number_in_fin_channel_full_speed * coolant_thermal_conductivity / hydraulic_diameter_of_cold_plate_channel # 定义全速下翅片等效对流换热系数 (W/m²*K) M9
fin_efficiency_full_speed = math.tanh(math.sqrt(2 * equivalent_convective_heat_transfer_coefficient_full_speed / cold_plate_thermal_conductivity / cold_plate_fin_thickness) * equivalent_cold_plate_channel_height) / (math.sqrt(2 * equivalent_convective_heat_transfer_coefficient_full_speed / cold_plate_thermal_conductivity / cold_plate_fin_thickness) * equivalent_cold_plate_channel_height) # 定义全速下流道肋效率 O9
equivalent_convective_heat_transfer_coefficient_cold_plate_full_speed = (1 + fin_area_ratio * fin_efficiency_full_speed) * equivalent_convective_heat_transfer_coefficient_full_speed # 定义全速下等效冷板基板对流换热系数 (W/m²*K) Q9
convective_heat_transfer_resistance_cold_plate_full_speed = 1 / equivalent_convective_heat_transfer_coefficient_cold_plate_full_speed / cold_plate_vertical_heat_transfer_area # 定义全速下冷板对流换热热阻 (℃/W)  S9
single_cold_plate_coolant_flow_heat_capacity_full_speed = single_full_speed_flow_rate / 60000 * coolant_density * coolant_specific_heat_capacity # 定义全速下单个冷板冷却液流量热容 (W/℃)  U9
coolant_flow_heat_capacity_through_plate_exchanger_full_speed = single_cold_plate_coolant_flow_heat_capacity_full_speed * 96 * 22 / 30 # 定义全速下通过板换冷却液流量热容 (W/℃)  W9
coolant_flow_heat_capacity_through_cold_plate_full_speed = coolant_flow_heat_capacity_through_plate_exchanger_full_speed / 22 * 30 # 定义全速下通过冷板冷却液流量热容 (W/℃)  Y9

cold_plate_coolant_flow_rate_secondary_speed = full_speed_flow_rate / full_speed_coolant_velocity * secondary_speed_coolant_velocity # 定义次级流速下单个冷板内冷却液流量 (L/min)  C10
f_factor_in_fin_channel_secondary_speed = 0.316 * reynolds_number_in_fin_channel_secondary_speed ** -0.25 # 定义次级流速下翅片流道内 f 因子  I10
equivalent_convective_heat_transfer_coefficient_secondary_speed = nu_number_in_fin_channel_secondary_speed * coolant_thermal_conductivity / hydraulic_diameter_of_cold_plate_channel # 定义次级流速下翅片等效对流换热系数 (W/m²*K)   M10
fin_efficiency_secondary_speed = math.tanh(math.sqrt(2 * equivalent_convective_heat_transfer_coefficient_secondary_speed / cold_plate_thermal_conductivity / cold_plate_fin_thickness) * equivalent_cold_plate_channel_height) / (math.sqrt(2 * equivalent_convective_heat_transfer_coefficient_secondary_speed / cold_plate_thermal_conductivity / cold_plate_fin_thickness) * equivalent_cold_plate_channel_height) # 定义次级流速下流道肋效率  O10
equivalent_convective_heat_transfer_coefficient_cold_plate_secondary_speed = (1 + fin_area_ratio * fin_efficiency_secondary_speed) * equivalent_convective_heat_transfer_coefficient_secondary_speed # 定义次级流速下等效冷板基板对流换热系数 (W/m²*K)  Q10
convective_heat_transfer_resistance_cold_plate_secondary_speed = 1 / equivalent_convective_heat_transfer_coefficient_cold_plate_secondary_speed / cold_plate_vertical_heat_transfer_area # 定义次级流速下冷板对流换热热阻 (℃/W)  S10
single_cold_plate_coolant_flow_heat_capacity_secondary_speed = cold_plate_coolant_flow_rate_secondary_speed / 60000 * coolant_density * coolant_specific_heat_capacity # 定义次级流速下单个冷板冷却液流量热容 (W/℃)  U10
coolant_flow_heat_capacity_through_plate_exchanger_secondary_speed = single_cold_plate_coolant_flow_heat_capacity_secondary_speed * 96 * 22 / 30 # 定义次级流速下通过板换冷却液流量热容 (W/℃)  W10
cold_plate_capacity = cold_plate_vertical_heat_transfer_area*equivalent_heat_capacity_thickness*cold_plate_density*cold_plate_specific_heat   #冷板热容  E8
N_PLATE_TOTAL = 52 * 96

# 充电和时间参数
charging_time = 7200  # 充电时间，单位：秒  E6
time_step = 1  # 时间步长，单位：秒
total_time = 8000  # 总时间，单位：秒

# 水泵功耗
full_speed_pump_power = 500  # W, 全速时水泵功耗  I5
low_speed_pump_power = 300   # W, 次级流速时水泵功耗   K5
pcs_pump_power = 1500  # PCS水泵功耗，单位：W  M5

# 环境参数
environment_temp = 25  # 环境温度，单位：摄氏度  M6
air_thermal_diffusivity = air_thermal_conductivity / air_density / air_specific_heat # 定义空气热扩散系数 (m²/s), C11

# 压缩机参数
compressor_delay_start_time = 30  #  压缩机延时启动时间（示例值） E4
target_coolant_temp = 18  # Q4: 供冷却液目标温度（示例值） 
condensor_compressor_power_dissipation_ratio = 0.8  # S6: 冷凝器压缩机功耗散热比
compressor_suction_superheat = 3  # 压缩机吸气过热度，单位：摄氏度      Q6
compressor_running_time_target_temp = 360  # 压缩机启动后达到理想供水温度的时间，单位：秒  G4 
extreme_cooling_capacity = 46000  # 极限工况额定Pack制冷量，单位：W  C5
extreme_heat_dissipation = 42000  # 极限工况额定PCS散热量，单位：W  E5
compressor_power_rating = 11000  # 额定工况单个压缩机功耗，单位：W  G5
extreme_fan_power = 3600  # 极限工况额定风扇功耗，单位：W  C6
evaporator_temp_diff = 0.5  # 假定蒸发器内两相温差，单位：摄氏度  I6
initial_condensing_temp = 45  # 初始冷凝温度，单位：摄氏度  O6
initial_condensing_subcool = 5  # 初始冷凝器过冷度，单位：摄氏度  U6
pump_switch_delay = 400  # 停充后切换次级流速的延迟时间，单位：秒  G6
# ----------------- 状态变量初始化 -----------------

# 初始化温度和功率变量
prev_top_temp = 22#℃
prev_mid_cell_temp_T2 = 22
prev_mid_cell_temp_T3 = 22
prev_mid_cell_temp_T4 = 22
prev_mid_cell_temp_T5 = 22
prev_mid_cell_temp_T6 = 22
prev_mid_cell_temp_T7 = 22
prev_mid_cell_temp_T8 = 22
prev_mid_cell_temp_T9 = 22
prev_bottom_temp = 22#℃
prev_cold_plate_temp = cold_plate_initial_temperature#℃
previous_cooling_capacity = 0#W
prev_cool_temp = 45#℃
pack_cooling_t = 0#s
heat_g = 0#W
PCS_work_t = 0#s
prev_PACK_cooling_t = 0#s
prev_single_cold_plate_hl = 0#W
prev_cold_plate_su_temp = 22#℃
vap_temp = 25#℃
cool_temp = 45#℃
compressor_hl =0#W
compressor_spe_work =13.3e3#kj/kg
cool_spe_cap = 167.16e3#kj/kg
prev_cool_cap = 0#W
comp_work= 0#W
prev_comp_work = 0#W
compressor_outlet_etha = 446.4e3#kj/kg
compressor_inlet_etha = 433.1e3#kj/kg
compressor_inlet_etro = 129.2#kj/kg*K
compressor_inlet_temp = 30#℃
vap_pres = 1.6                           #Mpa
condensor_pres = 2.72                        #Mpa
bottom_cell_temp = 22#℃
cold_plate_temp = 22#℃
cold_plate_su_temp = 22#℃
cold_plate_re_temp = 22#℃
prev_top_cell_temp = 22#℃
prev_bottom_cell_temp = 22#℃
prev_mid_cell_temp=22
cool_cap=0#W
condensor_inlet_temp=33#℃
condensor_outlet_etha=265.94#kj/kg
prev_compressor_hl=0#W
M_R410A=72.054 # g/mol
total_cold_plate_hl=0 # W
prev_cold_plate_return_flow = 0
prev_SOC=0
prev_battery_t=0
ELEC_SOC=0
prev_total_cold_plate_hl = 0.0  # W，上一步的系统总换热
prev_cool_spe_cap=0
# ----------------- 定义温度计算函数 -----------------

def battery_time(ELEC_SOC, prev_battery_t, dt=1.0, tol=1e-6):
    """
    Battery running time counter (s), robust near SOC≈0.

    Use hysteresis to avoid counting due to SOC noise near zero.
    - tol is treated as tol_off (reset threshold)
    - tol_on is set more conservatively to avoid false starts
    """
    tol_off = tol
    # more conservative start threshold (avoid noise up to ~1e-4)
    tol_on = max(1e-3, 100.0 * tol_off)  # default start at >=0.001 SOC, or >=100*tol_off

    if ELEC_SOC <= tol_off:
        return 0.0
    elif ELEC_SOC >= tol_on:
        return prev_battery_t + dt
    else:
        return prev_battery_t

def PCS_work_time (t): #PCS工作时间
    return t

def PACK_cooling_time(prev_PACK_cooling_time, bottom_cell_temperature,
                      on_temp=25.0, off_temp=23.0):
    if prev_PACK_cooling_time == 0:
        return 1 if bottom_cell_temperature >= on_temp else 0
    else:
        return prev_PACK_cooling_time + 1 if bottom_cell_temperature >= off_temp else 0

def SOC(t, smax=0.95):
    # 分段时间（秒）
    t1, t2, t3, t4 = 1945, 3324, 3648, 4812
    if t <= t1:
        return 0.0
    elif t <= t2:            # 线性充电
        return smax * (t - t1) / (t2 - t1)
    elif t <= t3:            # 平台保持
        return smax
    elif t <= t4:            # 线性放电
        return smax * (1.0 - (t - t3) / (t4 - t3))
    else:
        return 0.0

def heat_gen(charge_current, SOC, battery_time, charging_time, Tave_average, smax=0.95, eps=1e-6):
    # 1) 工况判定
    if battery_time <= 0 or battery_time > charging_time:
        return 0.0
    if SOC >= smax - eps:
        return 0.0
    Tave_K = Tave_average + 273.15  # ✅ 可逆热必须用 K
    Ra = (-112 * SOC**3 - 0.203 * SOC**2 * Tave_average + 0.000737 * SOC * Tave_average**2
          - 0.00000753 * Tave_average**3 + 301 * SOC**2 - 0.144 * Tave_average * SOC
          - 0.0061 * Tave_average**2 - 188 * SOC + 1.28 * Tave_average + 23.6) * 43 / 1000000.0
    Ra = max(Ra, 0.0)  # ✅ 内阻非负
    k = (-0.342 + 0.979 * SOC - 1.49 * SOC**2 + 0.741 * SOC**3) / 1000.0  # V/K
    Qirr = (charge_current ** 2) * Ra                          # W
    Qrev = - charge_current * Tave_K * k                       # W
    t1, t2, t3, t4 = 1945, 3324, 3648, 4812
    if t<=t1:
        return Qirr/ cell_segments
    elif t<=t2:
        return (Qirr+Qrev)/ cell_segments
    elif t<=t3:
        return Qirr/ cell_segments
    elif t<=t4:
        return (Qirr-Qrev)/ cell_segments
    return 0.0

def cold_plate_supply_flow(PACK_cooling_time, battery_time, single_full_speed_flow_rate, cold_plate_coolant_flow_rate_secondary_speed):
    if PACK_cooling_time < 1:
        return 0
    elif battery_time > charging_time + pump_switch_delay:
        return cold_plate_coolant_flow_rate_secondary_speed
    else:
        return single_full_speed_flow_rate

def cold_plate_return_flow(cold_plate_supply_flow):
    cold_plate_return_flow=cold_plate_supply_flow * N_PLATE_TOTAL
    return cold_plate_return_flow

# 新增两个函数：用总水量热容更新“供水体温”，用 m_dot*cp 算“回水温”
def update_supply_temperature(Ts_prev, Q_chiller, Q_load, pump_W, Cw_tot, dt=1.0):
    Q_net_to_water = (Q_load + 0.8*pump_W) - Q_chiller  # 正值→水升温
    return Ts_prev + (Q_net_to_water / Cw_tot) * dt

def compute_return_temperature(Ts, Q_load, pump_W, m_dot_total, cp):
    if m_dot_total <= 1e-12 or cp <= 0:
        return Ts
    return Ts + (Q_load + 0.8*pump_W) / (m_dot_total * cp)

def cold_plate_supply_temperature(prev_cold_plate_supply_temperature, prev_cool_cap, coolant_specific_heat_capacity,
                                 single_full_speed_flow_rate, cold_plate_coolant_flow_rate_secondary_speed, coolant_density,
                                 cold_plate_re_f, cold_plate_re_temp):
    # 没有循环就直接回水温（常温）——保持你原逻辑
    if cold_plate_re_f <= 0:
        return cold_plate_re_temp

    # 全系统总质量流量：cold_plate_re_f 是全系统回水总流量（L/min）
    m_dot_total = (cold_plate_re_f / 60000.0) * coolant_density  # kg/s

    # 供水温度的降幅：ΔT = Q / (ṁ * cp)，冷量为正时应使供水温度下降
    return prev_cold_plate_supply_temperature - prev_cool_cap / (m_dot_total * coolant_specific_heat_capacity)

def cold_plate_return_temperature(cold_plate_supply_temperature,
                                  total_cold_plate_heatloss,    # W（所有冷板合计把热量带入冷却液，建议为正）
                                  pump_power,                   # W（泵功，按 0.8 计入水侧）
                                  cold_plate_return_flow,       # L/min（合流量）
                                  coolant_density,              # kg/m³
                                  coolant_specific_heat_capacity):  # J/kg/K
    if (cold_plate_supply_temperature is None or
        total_cold_plate_heatloss is None or
        pump_power is None or
        cold_plate_return_flow is None or
        coolant_density is None or
        coolant_specific_heat_capacity is None):
        print("❌ Cannot calculate cold_plate_return_temperature: missing input.")
        return None
    if cold_plate_return_flow <= 0:
        return cold_plate_supply_temperature
    m_dot = (cold_plate_return_flow / 60000.0) * coolant_density  # kg/s
    Q_total = total_cold_plate_heatloss + 0.8 * pump_power        # W
    denom = m_dot * coolant_specific_heat_capacity                # W/K
    if denom <= 0:
        return cold_plate_supply_temperature
    return cold_plate_supply_temperature + Q_total / denom

def single_cold_plate_heatloss(cold_plate_supply_flow, cold_plate_temperature, cold_plate_supply_temperature, single_full_speed_flow_rate,
                               convective_heat_transfer_resistance_cold_plate_full_speed, convective_heat_transfer_resistance_cold_plate_secondary_speed):
    if cold_plate_supply_flow == 0:
        return 0
    elif cold_plate_supply_flow == single_full_speed_flow_rate:
        return (cold_plate_temperature - cold_plate_supply_temperature) / convective_heat_transfer_resistance_cold_plate_full_speed
    else:
        return (cold_plate_temperature - cold_plate_supply_temperature) / convective_heat_transfer_resistance_cold_plate_secondary_speed

def cold_plate_temperature(bottom_cell_temperature, prev_cold_plate_temperature, thermal_resistance_between_cell_base_and_cold_plate,
                           prev_single_cold_plate_heatloss, cold_plate_capacity):

    return ((bottom_cell_temperature - prev_cold_plate_temperature) / thermal_resistance_between_cell_base_and_cold_plate -
            prev_single_cold_plate_heatloss)/ cold_plate_capacity + prev_cold_plate_temperature

def total_cold_plate_heatloss(single_cold_plate_heatloss):

    total_cold_plate_heatloss=single_cold_plate_heatloss * N_PLATE_TOTAL

    return total_cold_plate_heatloss

def pump_power(cold_plate_supply_flow, single_full_speed_flow_rate, full_speed_pump_power, low_speed_pump_power):
    if cold_plate_supply_flow == 0:
        return 0
    elif cold_plate_supply_flow == single_full_speed_flow_rate:
        return full_speed_pump_power
    else:
        return low_speed_pump_power

def top_cell_temperature(heat_gen, prev_mid_cell_temperature_T2, previous_top_cell_temperature, thermal_resistance_between_adjacent_cell_nodes,
                         g, air_expansion_coeff, cell_ambient_temperature, natural_convection_gap_thickness, air_thermal_diffusivity,
                         air_viscosity, single_segment_natural_convection_height, air_thermal_conductivity, total_heat_transfer_area_thickness_gap,
                         natural_convection_gap_width, total_heat_transfer_area_width_gap, single_segment_cell_heat_capacity):
    term1 = heat_gen
    term2 = (prev_mid_cell_temperature_T2 - previous_top_cell_temperature) / thermal_resistance_between_adjacent_cell_nodes
    dT = abs(cell_ambient_temperature - previous_top_cell_temperature)
    Ra_star = (g * air_expansion_coeff * dT * single_segment_natural_convection_height * (
            natural_convection_gap_thickness ** 3) / (air_viscosity * air_thermal_diffusivity))
    Pr = air_viscosity / air_thermal_diffusivity
    Nu_slot = max(1.0, 0.68 + 0.670 * (Ra_star ** 0.25) / ((1.0 + (0.492 / Pr) ** (9.0 / 16.0)) ** (4.0 / 9.0)))
    h_th = Nu_slot * air_thermal_conductivity / max(natural_convection_gap_thickness, 1e-9)
    term3 = h_th  *  total_heat_transfer_area_thickness_gap * (cell_ambient_temperature - previous_top_cell_temperature)
    h_w = Nu_slot * air_thermal_conductivity / max(natural_convection_gap_width, 1e-9)
    term4 = h_w  *  total_heat_transfer_area_width_gap * (cell_ambient_temperature - previous_top_cell_temperature)
    result = (term1 + term2 + term3 + term4) / single_segment_cell_heat_capacity + previous_top_cell_temperature
    return result

def mid_cell_temperature_T2(heat_gen, top_cell_temperature, prev_mid_cell_temp_T2, prev_mid_cell_temp_T3, thermal_resistance_between_adjacent_cell_nodes,
                            single_segment_cell_heat_capacity, g, air_expansion_coeff, cell_ambient_temperature, natural_convection_gap_thickness,
                            air_thermal_diffusivity, air_viscosity, single_segment_natural_convection_height, air_thermal_conductivity,
                            total_heat_transfer_area_thickness_gap, natural_convection_gap_width, total_heat_transfer_area_width_gap):
    term1 = heat_gen
    term2 = (top_cell_temperature - prev_mid_cell_temp_T2) / thermal_resistance_between_adjacent_cell_nodes
    term3 = (prev_mid_cell_temp_T3 - prev_mid_cell_temp_T2) / thermal_resistance_between_adjacent_cell_nodes
    dT = abs(cell_ambient_temperature - prev_mid_cell_temp_T2)
    Ra_star = (g * air_expansion_coeff * dT * single_segment_natural_convection_height * (
            natural_convection_gap_thickness ** 3) / (air_viscosity * air_thermal_diffusivity))
    Pr = air_viscosity / air_thermal_diffusivity
    Nu_slot = max(1.0, 0.68 + 0.670 * (Ra_star ** 0.25) / ((1.0 + (0.492 / Pr) ** (9.0 / 16.0)) ** (4.0 / 9.0)))
    h_th = Nu_slot * air_thermal_conductivity / max(natural_convection_gap_thickness, 1e-9)
    term4 = h_th  *  total_heat_transfer_area_thickness_gap * (cell_ambient_temperature - prev_mid_cell_temp_T2)
    h_w = Nu_slot * air_thermal_conductivity / max(natural_convection_gap_width, 1e-9)
    term5 = h_w  *  total_heat_transfer_area_width_gap * (cell_ambient_temperature - prev_mid_cell_temp_T2)
    return (term1 + term2 + term3 + term4 + term5) / single_segment_cell_heat_capacity + prev_mid_cell_temp_T2

def mid_cell_temperature_T3(heat_gen, mid_cell_temp_T2, prev_mid_cell_temp_T3, prev_mid_cell_temp_T4, thermal_resistance_between_adjacent_cell_nodes,
                            single_segment_cell_heat_capacity, g, air_expansion_coeff, cell_ambient_temperature, natural_convection_gap_thickness,
                            air_thermal_diffusivity, air_viscosity, single_segment_natural_convection_height, air_thermal_conductivity,
                            total_heat_transfer_area_thickness_gap, natural_convection_gap_width, total_heat_transfer_area_width_gap):
    term1 = heat_gen
    term2 = (mid_cell_temp_T2 - prev_mid_cell_temp_T3) / thermal_resistance_between_adjacent_cell_nodes
    term3 = (prev_mid_cell_temp_T4 - prev_mid_cell_temp_T3) / thermal_resistance_between_adjacent_cell_nodes
    dT = abs(cell_ambient_temperature - prev_mid_cell_temp_T3)
    Ra_star = (g * air_expansion_coeff * dT * single_segment_natural_convection_height * (
            natural_convection_gap_thickness ** 3) / (air_viscosity * air_thermal_diffusivity))
    Pr = air_viscosity / air_thermal_diffusivity
    Nu_slot = max(1.0, 0.68 + 0.670 * (Ra_star ** 0.25) / ((1.0 + (0.492 / Pr) ** (9.0 / 16.0)) ** (4.0 / 9.0)))
    h_th = Nu_slot * air_thermal_conductivity / max(natural_convection_gap_thickness, 1e-9)
    term4 = h_th  * total_heat_transfer_area_thickness_gap * (cell_ambient_temperature - prev_mid_cell_temp_T3)
    h_w = Nu_slot * air_thermal_conductivity / max(natural_convection_gap_width, 1e-9)
    term5 = h_w  * total_heat_transfer_area_width_gap * (cell_ambient_temperature - prev_mid_cell_temp_T3)
    return (term1 + term2 + term3 + term4 + term5) / single_segment_cell_heat_capacity + prev_mid_cell_temp_T3

def mid_cell_temperature_T4(heat_gen, mid_cell_temp_T3, prev_mid_cell_temp_T4, prev_mid_cell_temp_T5, thermal_resistance_between_adjacent_cell_nodes,
                            single_segment_cell_heat_capacity, g, air_expansion_coeff, cell_ambient_temperature, natural_convection_gap_thickness,
                            air_thermal_diffusivity, air_viscosity, single_segment_natural_convection_height, air_thermal_conductivity,
                            total_heat_transfer_area_thickness_gap, natural_convection_gap_width, total_heat_transfer_area_width_gap):
    term1 = heat_gen
    term2 = (mid_cell_temp_T3 - prev_mid_cell_temp_T4) / thermal_resistance_between_adjacent_cell_nodes
    term3 = (prev_mid_cell_temp_T5 - prev_mid_cell_temp_T4) / thermal_resistance_between_adjacent_cell_nodes
    dT = abs(cell_ambient_temperature - prev_mid_cell_temp_T4)
    Ra_star = (g * air_expansion_coeff * dT * single_segment_natural_convection_height * (
            natural_convection_gap_thickness ** 3) / (air_viscosity * air_thermal_diffusivity))
    Pr = air_viscosity / air_thermal_diffusivity
    Nu_slot = max(1.0, 0.68 + 0.670 * (Ra_star ** 0.25) / ((1.0 + (0.492 / Pr) ** (9.0 / 16.0)) ** (4.0 / 9.0)))
    h_th = Nu_slot * air_thermal_conductivity / max(natural_convection_gap_thickness, 1e-9)
    term4 = h_th  *  total_heat_transfer_area_thickness_gap * (cell_ambient_temperature - prev_mid_cell_temp_T4)
    h_w = Nu_slot * air_thermal_conductivity / max(natural_convection_gap_width, 1e-9)
    term5 = h_w  *  total_heat_transfer_area_width_gap * (cell_ambient_temperature - prev_mid_cell_temp_T4)
    return (term1 + term2 + term3 + term4 + term5) / single_segment_cell_heat_capacity + prev_mid_cell_temp_T4

def mid_cell_temperature_T5(heat_gen, mid_cell_temp_T4, prev_mid_cell_temp_T5, prev_mid_cell_temp_T6, thermal_resistance_between_adjacent_cell_nodes,
                            single_segment_cell_heat_capacity, g, air_expansion_coeff, cell_ambient_temperature, natural_convection_gap_thickness,
                            air_thermal_diffusivity, air_viscosity, single_segment_natural_convection_height, air_thermal_conductivity,
                            total_heat_transfer_area_thickness_gap, natural_convection_gap_width, total_heat_transfer_area_width_gap):
    term1 = heat_gen
    term2 = (mid_cell_temp_T4 - prev_mid_cell_temp_T5) / thermal_resistance_between_adjacent_cell_nodes
    term3 = (prev_mid_cell_temp_T6 - prev_mid_cell_temp_T5) / thermal_resistance_between_adjacent_cell_nodes
    dT = abs(cell_ambient_temperature - prev_mid_cell_temp_T5)
    Ra_star = (g * air_expansion_coeff * dT * single_segment_natural_convection_height * (
            natural_convection_gap_thickness ** 3) / (air_viscosity * air_thermal_diffusivity))
    Pr = air_viscosity / air_thermal_diffusivity
    Nu_slot = max(1.0, 0.68 + 0.670 * (Ra_star ** 0.25) / ((1.0 + (0.492 / Pr) ** (9.0 / 16.0)) ** (4.0 / 9.0)))
    h_th = Nu_slot * air_thermal_conductivity / max(natural_convection_gap_thickness, 1e-9)
    term4 = h_th  * total_heat_transfer_area_thickness_gap * (cell_ambient_temperature - prev_mid_cell_temp_T5)
    h_w = Nu_slot * air_thermal_conductivity / max(natural_convection_gap_width, 1e-9)
    term5 = h_w  * total_heat_transfer_area_width_gap * (cell_ambient_temperature - prev_mid_cell_temp_T5)
    return (term1 + term2 + term3 + term4 + term5) / single_segment_cell_heat_capacity + prev_mid_cell_temp_T5

def mid_cell_temperature_T6(heat_gen, mid_cell_temp_T5, prev_mid_cell_temp_T6, prev_mid_cell_temp_T7, thermal_resistance_between_adjacent_cell_nodes,
                            single_segment_cell_heat_capacity, g, air_expansion_coeff, cell_ambient_temperature, natural_convection_gap_thickness,
                            air_thermal_diffusivity, air_viscosity, single_segment_natural_convection_height, air_thermal_conductivity,
                            total_heat_transfer_area_thickness_gap, natural_convection_gap_width, total_heat_transfer_area_width_gap):
    term1 = heat_gen
    term2 = (mid_cell_temp_T5 - prev_mid_cell_temp_T6) / thermal_resistance_between_adjacent_cell_nodes
    term3 = (prev_mid_cell_temp_T7 - prev_mid_cell_temp_T6) / thermal_resistance_between_adjacent_cell_nodes
    dT = abs(cell_ambient_temperature - prev_mid_cell_temp_T6)
    Ra_star = (g * air_expansion_coeff * dT * single_segment_natural_convection_height * (
            natural_convection_gap_thickness ** 3) / (air_viscosity * air_thermal_diffusivity))
    Pr = air_viscosity / air_thermal_diffusivity
    Nu_slot = max(1.0, 0.68 + 0.670 * (Ra_star ** 0.25) / ((1.0 + (0.492 / Pr) ** (9.0 / 16.0)) ** (4.0 / 9.0)))
    h_th = Nu_slot * air_thermal_conductivity / max(natural_convection_gap_thickness, 1e-9)
    term4 = h_th  * total_heat_transfer_area_thickness_gap * (cell_ambient_temperature - prev_mid_cell_temp_T6)
    h_w = Nu_slot * air_thermal_conductivity / max(natural_convection_gap_width, 1e-9)
    term5 = h_w  * total_heat_transfer_area_width_gap * (cell_ambient_temperature - prev_mid_cell_temp_T6)
    return (term1 + term2 + term3 + term4 + term5) / single_segment_cell_heat_capacity + prev_mid_cell_temp_T6

def mid_cell_temperature_T7(heat_gen, mid_cell_temp_T6, prev_mid_cell_temp_T7, prev_mid_cell_temp_T8, thermal_resistance_between_adjacent_cell_nodes,
                            single_segment_cell_heat_capacity, g, air_expansion_coeff, cell_ambient_temperature, natural_convection_gap_thickness,
                            air_thermal_diffusivity, air_viscosity, single_segment_natural_convection_height, air_thermal_conductivity,
                            total_heat_transfer_area_thickness_gap, natural_convection_gap_width, total_heat_transfer_area_width_gap):
    term1 = heat_gen
    term2 = (mid_cell_temp_T6 - prev_mid_cell_temp_T7) / thermal_resistance_between_adjacent_cell_nodes
    term3 = (prev_mid_cell_temp_T8 - prev_mid_cell_temp_T7) / thermal_resistance_between_adjacent_cell_nodes
    dT = abs(cell_ambient_temperature - prev_mid_cell_temp_T7)
    Ra_star = (g * air_expansion_coeff * dT * single_segment_natural_convection_height * (
            natural_convection_gap_thickness ** 3) / (air_viscosity * air_thermal_diffusivity))
    Pr = air_viscosity / air_thermal_diffusivity
    Nu_slot = max(1.0, 0.68 + 0.670 * (Ra_star ** 0.25) / ((1.0 + (0.492 / Pr) ** (9.0 / 16.0)) ** (4.0 / 9.0)))
    h_th = Nu_slot * air_thermal_conductivity / max(natural_convection_gap_thickness, 1e-9)
    term4 = h_th  *  total_heat_transfer_area_thickness_gap * (cell_ambient_temperature - prev_mid_cell_temp_T7)
    h_w = Nu_slot * air_thermal_conductivity / max(natural_convection_gap_width, 1e-9)
    term5 = h_w  *  total_heat_transfer_area_width_gap * (cell_ambient_temperature - prev_mid_cell_temp_T7)
    return (term1 + term2 + term3 + term4 + term5) / single_segment_cell_heat_capacity + prev_mid_cell_temp_T7

def mid_cell_temperature_T8(heat_gen, mid_cell_temp_T7, prev_mid_cell_temp_T8, prev_mid_cell_temp_T9, thermal_resistance_between_adjacent_cell_nodes,
                            single_segment_cell_heat_capacity, g, air_expansion_coeff, cell_ambient_temperature, natural_convection_gap_thickness,
                            air_thermal_diffusivity, air_viscosity, single_segment_natural_convection_height, air_thermal_conductivity,
                            total_heat_transfer_area_thickness_gap, natural_convection_gap_width, total_heat_transfer_area_width_gap):
    term1 = heat_gen
    term2 = (mid_cell_temp_T7 - prev_mid_cell_temp_T8) / thermal_resistance_between_adjacent_cell_nodes
    term3 = (prev_mid_cell_temp_T9 - prev_mid_cell_temp_T8) / thermal_resistance_between_adjacent_cell_nodes
    dT = abs(cell_ambient_temperature - prev_mid_cell_temp_T8)
    Ra_star = (g * air_expansion_coeff * dT * single_segment_natural_convection_height * (
            natural_convection_gap_thickness ** 3) / (air_viscosity * air_thermal_diffusivity))
    Pr = air_viscosity / air_thermal_diffusivity
    Nu_slot = max(1.0, 0.68 + 0.670 * (Ra_star ** 0.25) / ((1.0 + (0.492 / Pr) ** (9.0 / 16.0)) ** (4.0 / 9.0)))
    h_th = Nu_slot * air_thermal_conductivity / max(natural_convection_gap_thickness, 1e-9)
    term4 = h_th   * total_heat_transfer_area_thickness_gap * (cell_ambient_temperature - prev_mid_cell_temp_T8)
    h_w = Nu_slot * air_thermal_conductivity / max(natural_convection_gap_width, 1e-9)
    term5 = h_w   * total_heat_transfer_area_width_gap * (cell_ambient_temperature - prev_mid_cell_temp_T8)
    return (term1 + term2 + term3 + term4 + term5) / single_segment_cell_heat_capacity + prev_mid_cell_temp_T8

def mid_cell_temperature_T9(heat_gen, mid_cell_temp_T8, prev_mid_cell_temp_T9, prev_bottom_cell_temp, thermal_resistance_between_adjacent_cell_nodes,
                            single_segment_cell_heat_capacity, g, air_expansion_coeff, cell_ambient_temperature, natural_convection_gap_thickness,
                            air_thermal_diffusivity, air_viscosity, single_segment_natural_convection_height, air_thermal_conductivity,
                            total_heat_transfer_area_thickness_gap, natural_convection_gap_width, total_heat_transfer_area_width_gap):
    term1 = heat_gen
    term2 = (mid_cell_temp_T8 - prev_mid_cell_temp_T9) / thermal_resistance_between_adjacent_cell_nodes
    term3 = (prev_bottom_cell_temp - prev_mid_cell_temp_T9) / thermal_resistance_between_adjacent_cell_nodes
    dT = abs(cell_ambient_temperature - prev_mid_cell_temp_T9)
    Ra_star = (g * air_expansion_coeff * dT * single_segment_natural_convection_height * (
            natural_convection_gap_thickness ** 3) / (air_viscosity * air_thermal_diffusivity))
    Pr = air_viscosity / air_thermal_diffusivity
    Nu_slot = max(1.0, 0.68 + 0.670 * (Ra_star ** 0.25) / ((1.0 + (0.492 / Pr) ** (9.0 / 16.0)) ** (4.0 / 9.0)))
    h_th = Nu_slot * air_thermal_conductivity / max(natural_convection_gap_thickness, 1e-9)
    h_w = Nu_slot * air_thermal_conductivity / max(natural_convection_gap_width, 1e-9)
    term4 = h_th * total_heat_transfer_area_thickness_gap * (cell_ambient_temperature - prev_mid_cell_temp_T9)
    term5 = h_w * total_heat_transfer_area_width_gap * (cell_ambient_temperature - prev_mid_cell_temp_T9)

    return (term1 + term2 + term3 + term4 + term5) / single_segment_cell_heat_capacity + prev_mid_cell_temp_T9

def bottom_cell_temperature(heat_gen, mid_cell_temperature_T9, prev_bottom_cell_temp, prev_cold_plate_temperature,thermal_resistance_between_cell_base_and_cold_plate,
                            single_segment_cell_heat_capacity, g, air_expansion_coeff, cell_ambient_temperature, natural_convection_gap_thickness,
                            air_thermal_diffusivity, air_viscosity, single_segment_natural_convection_height, air_thermal_conductivity,
                            total_heat_transfer_area_thickness_gap, natural_convection_gap_width, total_heat_transfer_area_width_gap):
    term1 = heat_gen
    term2 = (mid_cell_temperature_T9 - prev_bottom_cell_temp) / thermal_resistance_between_adjacent_cell_nodes
    term3 = (prev_cold_plate_temperature - prev_bottom_cell_temp) / thermal_resistance_between_cell_base_and_cold_plate
    dT = abs(cell_ambient_temperature - prev_bottom_cell_temp)
    Ra_star = (g * air_expansion_coeff * dT * single_segment_natural_convection_height * (natural_convection_gap_thickness ** 3)) / (air_viscosity * air_thermal_diffusivity)
    Pr = air_viscosity / air_thermal_diffusivity
    Nu_slot = max(1.0, 0.68 + 0.670 * (Ra_star ** 0.25) / ((1.0 + (0.492 / Pr) ** (9.0 / 16.0)) ** (4.0 / 9.0)))
    h_th = Nu_slot * air_thermal_conductivity / max(natural_convection_gap_thickness, 1e-9)
    term4 = h_th  * total_heat_transfer_area_thickness_gap * (cell_ambient_temperature - prev_bottom_cell_temp)
    h_w = Nu_slot * air_thermal_conductivity / max(natural_convection_gap_width, 1e-9)
    term5 = h_w  * total_heat_transfer_area_width_gap * (cell_ambient_temperature - prev_bottom_cell_temp)
    return (term1 + term2 + term3 + term4 + term5) / single_segment_cell_heat_capacity + prev_bottom_cell_temp

def difference_temperature(bottom_cell_temperature,top_cell_temperature):

    return bottom_cell_temperature - top_cell_temperature

def cool_capacity(compressor_compression_work, compressor_specific_work, cool_specific_capacity):
    if (compressor_compression_work is None or
        compressor_specific_work is None or
        cool_specific_capacity is None):
        print("❌ Cannot calculate cool_capacity: One or more inputs are None.")
        print(f"compressor_compression_work = {compressor_compression_work}")
        print(f"compressor_specific_work = {compressor_specific_work}")
        print(f"cool_specific_capacity = {cool_specific_capacity}")
        return None
    if compressor_specific_work == 0:
        print("❌ Cannot calculate cool_capacity: compressor_specific_work is zero (division by zero).")
        return None
    return compressor_compression_work * cool_specific_capacity /  compressor_specific_work

def compressor_specific_work(compressor_outlet_enthalpy, compressor_inlet_enthalpy):
    if compressor_outlet_enthalpy is None or compressor_inlet_enthalpy is None:
        print("❌ Cannot calculate compressor_specific_work: Missing enthalpy input.")
        print(f"compressor_outlet_enthalpy = {compressor_outlet_enthalpy}")
        print(f"compressor_inlet_enthalpy = {compressor_inlet_enthalpy}")
        return None
    return compressor_outlet_enthalpy - compressor_inlet_enthalpy

def compressor_compression_work(compressor_work, compressor_isentropic_efficiency):
    if compressor_work is None or compressor_isentropic_efficiency is None:
        print("❌ Cannot calculate compressor_compression_work: Missing input.")
        return None
    return compressor_work * compressor_isentropic_efficiency

def compressor_work(PACK_cooling_time, compressor_delay_start_time, compressor_running_time_target_temp,
                    cold_plate_supply_temperature, target_coolant_temp, total_cold_plate_heatloss,
                    cool_specific_capacity, compressor_specific_work, compressor_isentropic_efficiency,
                    cool_temperature, condensor_inlet_temperature, condensor_compressor_power_dissipation_ratio,
                    compressor_power_rating, prev_compressor_work):
    variables = [PACK_cooling_time, compressor_delay_start_time, compressor_running_time_target_temp,
                 cold_plate_supply_temperature, target_coolant_temp, total_cold_plate_heatloss,
                 cool_specific_capacity, compressor_specific_work, compressor_isentropic_efficiency,
                 cool_temperature, condensor_inlet_temperature, condensor_compressor_power_dissipation_ratio,
                 compressor_power_rating, prev_compressor_work]
    if any(v is None for v in variables):
        print("❌ Cannot calculate compressor_work: Some input is None.")
        return None
    if cool_specific_capacity == 0 or compressor_specific_work == 0 or compressor_isentropic_efficiency == 0:
        print("❌ Cannot calculate compressor_work: Division by zero detected.")
        return None

    if PACK_cooling_time < compressor_delay_start_time:
        return 0

    if PACK_cooling_time < (compressor_delay_start_time + compressor_running_time_target_temp):
        if cold_plate_supply_temperature <= target_coolant_temp:
            work = total_cold_plate_heatloss / cool_specific_capacity * compressor_specific_work / compressor_isentropic_efficiency
        else:
            if cool_temperature >= 62:
                temp1 = 66400 / 17 * (cool_temperature - condensor_inlet_temperature) / (
                    condensor_compressor_power_dissipation_ratio + compressor_isentropic_efficiency / compressor_specific_work * cool_specific_capacity)
                temp2 = compressor_power_rating * 2 / compressor_running_time_target_temp * (
                    PACK_cooling_time - compressor_delay_start_time)
                work = min(temp1, temp2)
            else:
                work = compressor_power_rating * 2 / compressor_running_time_target_temp * (
                    PACK_cooling_time - compressor_delay_start_time)
    else:
        if cold_plate_supply_temperature <= target_coolant_temp:
            work = total_cold_plate_heatloss / cool_specific_capacity * compressor_specific_work / compressor_isentropic_efficiency
        else:
            if cool_temperature >= 62:
                temp1 = 66400 / 17 * (cool_temperature - condensor_inlet_temperature) / (
                    condensor_compressor_power_dissipation_ratio + compressor_isentropic_efficiency / compressor_specific_work * cool_specific_capacity)
                work = min(temp1, compressor_power_rating * 2)
            else:
                work = min(prev_compressor_work * 1.006, compressor_power_rating * 2)

    t_since_on = max(0.0, PACK_cooling_time - compressor_delay_start_time)
    ramp = min(1.0, t_since_on / 400.0)  # 0 → 1 均匀爬升，用时 400 s
    return work * ramp * 1.2

def compressor_isentropic_efficiency(vap_temperature, cool_temperature):
    if vap_temperature is None or cool_temperature is None:
        print("❌ Cannot calculate compressor_isentropic_efficiency: Input temperature is None.")
        return None
    eta = (0.40646 - 0.01007 * vap_temperature + 0.00901 * cool_temperature - 0.0000753806 * vap_temperature**2 - 0.0000785055 * cool_temperature**2 + 0.000159011 * vap_temperature * cool_temperature)
    return eta

def latent_heat_evap(P_evap, RP):
    """
    P_evap: MPa
    return: J/kg
    """
    # 饱和蒸气
    res_g = RP.PQFLSHdll(P_evap*1000.0, 1.0, [1.0], 1)
    # 饱和液体
    res_f = RP.PQFLSHdll(P_evap*1000.0, 0.0, [1.0], 1)

    if res_g.ierr > 0 or res_f.ierr > 0:
        raise ValueError("REFPROP error in latent_heat_evap")

    h_g = res_g.h / (M_R410A/1000.0)  # J/kg
    h_f = res_f.h / (M_R410A/1000.0)  # J/kg
    return h_g - h_f

def solve_evap_pressure(cold_plate_re_temp,
                         cold_plate_su_temp,
                         m_dot_water,
                         cp_water,
                         m_dot_ref,
                         P_low,
                         P_high,
                         RP,
                         tol=1e-3,
                         max_iter=50):
    """
    能量平衡解蒸发压力
    返回：P_evap (MPa)
    """

    Q_water = m_dot_water * cp_water * (cold_plate_re_temp - cold_plate_su_temp)  # W

    if Q_water <= 0:
        return P_low

    for _ in range(max_iter):
        P_mid = 0.5 * (P_low + P_high)
        L_mid = latent_heat_evap(P_mid, RP)     # J/kg
        Q_ref = m_dot_ref * L_mid                # W

        if abs(Q_ref - Q_water) / Q_water < tol:
            return P_mid

        if Q_ref > Q_water:
            P_high = P_mid
        else:
            P_low = P_mid

    return P_mid

def evap_temperature_from_pressure(P_evap, RP):
    res = RP.PQFLSHdll(P_evap*1000.0, 1.0, [1.0], 1)
    if res.ierr > 0:
        raise ValueError("REFPROP error in evap_temperature")
    return res.T - 273.15

def cool_temperature(prev_compressor_heatloss, condensor_inlet_temperature, prev_cool_temperature, compressor_work):
    if prev_compressor_heatloss is None or condensor_inlet_temperature is None or prev_cool_temperature is None:
        print("❌ Cannot calculate cool_temperature: Missing input value.")
        return None
    # 压缩机工作：向“进风温度 + 负荷放大后的接近温差”一阶收敛
    if compressor_work > 0:
        return prev_cool_temperature + min(1.0, time_step / compressor_running_time_target_temp) * (
            max(condensor_inlet_temperature + 5,
                condensor_inlet_temperature + (prev_compressor_heatloss / 66400.0) * 17.0)  # 保留你原本的 17/66400 比例
            - prev_cool_temperature
        )
    # 压缩机关停：向进风温度+5 K 回落，时间尺度用已有的 pump_switch_delay
    return prev_cool_temperature + min(1.0, time_step / pump_switch_delay) * (
        (condensor_inlet_temperature + 5) - prev_cool_temperature
    )

def condensor_inlet_temperature(PCS_work_time, environment_temp, charging_time):
    if PCS_work_time < 1:
        return environment_temp
    elif PCS_work_time > charging_time:
        return environment_temp
    else:
        return environment_temp + 8

def compressor_heatloss(cool_capacity, condensor_compressor_power_dissipation_ratio, compressor_isentropic_efficiency, compressor_specific_work, cool_specific_capacity):
    if (cool_capacity is None or
        condensor_compressor_power_dissipation_ratio is None or
        compressor_isentropic_efficiency is None or
        compressor_specific_work is None or
        cool_specific_capacity is None):
        print("❌ Cannot calculate compressor_heatloss: One or more inputs are None.")
        return None
    if compressor_specific_work == 0:
        print("❌ Cannot calculate compressor_heatloss: compressor_specific_work is zero (division by zero).")
        return None
    return cool_capacity * (
        condensor_compressor_power_dissipation_ratio +
        (compressor_isentropic_efficiency * compressor_specific_work) / cool_specific_capacity
    ) * 1.2

def cool_specific_capacity(compressor_inlet_enthalpy, condensor_outlet_enthalpy):
    # 确保在计算 cool_specific_capacity 时，这些焓值不为 None
    if compressor_inlet_enthalpy is None or condensor_outlet_enthalpy is None:
        print("❌ Cannot calculate cool_specific_capacity: Missing enthalpy input.")
        print(f"compressor_inlet_enthalpy = {compressor_inlet_enthalpy}")
        print(f"condensor_outlet_enthalpy = {condensor_outlet_enthalpy}")
        return None
    return compressor_inlet_enthalpy - condensor_outlet_enthalpy

def compressor_outlet_enthalpy(condensor_pressure, compressor_inlet_entropy, RP):
    print(f"📌 condensor_pressure = {condensor_pressure:.5f} MPa")
    try:
        result = RP.PSFLSHdll(condensor_pressure*1000, compressor_inlet_entropy*M_R410A/1000, [1.0])
        if result.ierr > 0:
            raise ValueError(f"Error in compressor_outlet_enthalpy: {result.herr}")
        return result.h/(M_R410A/1000) #min(440, result.h/72)   # M_R410A=72
    except Exception as e:
        print(f"Failed to calculate compressor_outlet_enthalpy: {e}")
        return None  # 返回 None 表示计算失败

def compressor_inlet_enthalpy(compressor_inlet_temperature, vap_pressure, RP):
    try:
        result = RP.TPFLSHdll(compressor_inlet_temperature+273.15, vap_pressure * 1000, [1.0])
        if result.ierr > 0:
            raise ValueError(f"Error in compressor_inlet_enthalpy: {result.herr}")
        return result.h/(M_R410A/1000)# max(430, result.h/72)# M_R410A=72
    except Exception as e:
        print(f"Failed to calculate compressor_inlet_enthalpy: {e}")
        return None  # 返回 None 表示计算失败

def condensor_outlet_enthalpy(condensor_outlet_temperature, condensor_pressure, RP):
    try:
        result = RP.TPFLSHdll(condensor_outlet_temperature+273.15, condensor_pressure*1000, [1.0])
        if result.ierr > 0:
            raise ValueError(f"Error in condensor_outlet_enthalpy: {result.herr}")
        return result.h/(M_R410A/1000)# M_R410A=72
    except Exception as e:
        print(f"Failed to calculate condensor_outlet_enthalpy: {e}")
        return None  # 返回 None 表示计算失败

def condensor_outlet_temperature(cool_temperature):
    if cool_temperature is None:
        print("❌ Cannot calculate condensor_outlet_temperature: cool_temperature is None.")
        return None
    return cool_temperature - 5

def condensor_pressure(cool_temperature, RP):
    print(f"📎 cool_temperature = {cool_temperature} °C")
    try:
        result = RP.TQFLSHdll(cool_temperature+273.15, 1.0, [1.0], 1)
        if result.ierr > 0:
            raise ValueError(f"REFPROP error: {result.herr}")
        return result.P / 1000   # 返回 MPa（原单位是 kPa）
    except Exception as e:
        print(f"Failed to get condensor pressure: {e}")
        return None

def compressor_inlet_entropy(compressor_inlet_temperature, vap_pressure, RP):
    if compressor_inlet_temperature is None:
        print("🚫 compressor_inlet_temperature is None!")
        return None
    try:
        result = RP.TPFLSHdll(compressor_inlet_temperature+273.15, vap_pressure*1000, [1.0])   #RP.TQFLSHdll(compressor_inlet_temperature + 273.15, 1.0, [1.0], 1)
        entropy = result.s /(M_R410A/ 1000)
        print(f"🧪 compressor_inlet_entropy = {entropy:.5f} J/mol·K")  # ✅ 打印熵值
        return entropy
    except Exception as e:
        print(f"Failed to calculate compressor_inlet_entropy: {e}")
        return None

def compressor_inlet_temperature(vap_temperature, compressor_suction_superheat):
    if vap_temperature is None or compressor_suction_superheat is None:
        print("❌ Cannot calculate compressor_inlet_temperature: Missing input.")
        return None
    return vap_temperature + compressor_suction_superheat

def vap_pressure(vap_temperature, RP):
    try:
        result = RP.TQFLSHdll(vap_temperature + 273.15, 1.0, [1.0], 1)  # 1 = 饱和蒸气
        if result.ierr > 0:
            raise ValueError(f"REFPROP error: {result.herr}")
        return result.P / 1000  # 返回 MPa（原单位是 kPa）
    except Exception as e:
        print(f"Failed to get vap_pressure: {e}")
        return None

def trace_value(name, value):
    if value is None:
        if name not in printed_errors:
            print(f"🚫 {name} = None ❌")
            printed_errors.add(name)
    else:
        if name not in printed_errors:  # ✅ 可选，只打印一次成功
            print(f"✅ {name} = {value}")
            printed_errors.add(name)
    return value

def write_csv_row(file_path, row_data):
    file_exists = os.path.exists(file_path)

# ----------------- 主时间循环 -----------------
printed_errors = set()
row_data = {}  # ✅ 提前加在循环开始前或函数最前面
file_path = "simulation_results.csv"
write_header = not os.path.exists(file_path)  # 如果文件不存在，写入表头


for t in range(0, total_time + 1, time_step):

    prev_PACK_cooling_t = prev_PACK_cooling_t if prev_PACK_cooling_t is not None else 0
    prev_cold_plate_su_temp = prev_cold_plate_su_temp if prev_cold_plate_su_temp is not None else 25
    prev_cold_plate_temp = prev_cold_plate_temp if prev_cold_plate_temp is not None else 25
    prev_single_cold_plate_hl = prev_single_cold_plate_hl if prev_single_cold_plate_hl is not None else 0
    prev_mid_cell_temp = prev_mid_cell_temp if prev_mid_cell_temp is not None else 25
    prev_top_cell_temp = prev_top_cell_temp if prev_top_cell_temp is not None else 25
    prev_bottom_cell_temp = prev_bottom_cell_temp if prev_bottom_cell_temp is not None else 25
    prev_cool_cap = prev_cool_cap if prev_cool_cap is not None else 0
    prev_compressor_hl = prev_compressor_hl if prev_compressor_hl is not None else 0
    prev_cool_temp = prev_cool_temp if prev_cool_temp is not None else 25
    prev_comp_work = prev_comp_work if prev_comp_work is not None else 0

    ELEC_SOC = SOC(t, smax=0.95)

    battery_t = battery_time(ELEC_SOC, prev_battery_t, dt=1.0, tol=1e-6)

    PCS_work_t = PCS_work_time(t)

    PACK_cooling_t = PACK_cooling_time(prev_PACK_cooling_t, bottom_cell_temp, cell_temperature_limit)

    Tave_prev = (
                        prev_top_cell_temp +
                        prev_mid_cell_temp_T2 +
                        prev_mid_cell_temp_T3 +
                        prev_mid_cell_temp_T4 +
                        prev_mid_cell_temp_T5 +
                        prev_mid_cell_temp_T6 +
                        prev_mid_cell_temp_T7 +
                        prev_mid_cell_temp_T8 +
                        prev_mid_cell_temp_T9 +
                        prev_bottom_cell_temp
                ) / 10.0

    heat_g = heat_gen(charge_current, ELEC_SOC, battery_t, charging_time, Tave_prev, eps=1e-6)

    cold_plate_s_f = cold_plate_supply_flow(PACK_cooling_t, battery_t, single_full_speed_flow_rate, cold_plate_coolant_flow_rate_secondary_speed)

    cold_plate_re_f = cold_plate_return_flow(cold_plate_s_f)

    m_dot_total = (cold_plate_re_f / 60000.0) * coolant_density

    pump_p = pump_power(cold_plate_s_f, single_full_speed_flow_rate, full_speed_pump_power, low_speed_pump_power)

    cold_plate_su_temp = cold_plate_supply_temperature(prev_cold_plate_su_temp, prev_cool_cap, coolant_specific_heat_capacity,
                                  single_full_speed_flow_rate, cold_plate_coolant_flow_rate_secondary_speed,
                                  coolant_density,
                                  cold_plate_re_f, cold_plate_re_temp)

    single_cold_plate_hl = single_cold_plate_heatloss(
        cold_plate_s_f,
        prev_cold_plate_temp,
        cold_plate_su_temp,
        single_full_speed_flow_rate,
        convective_heat_transfer_resistance_cold_plate_full_speed,
        convective_heat_transfer_resistance_cold_plate_secondary_speed
    )

    cold_plate_temp = cold_plate_temperature(
        bottom_cell_temp,
        prev_cold_plate_temp,
        thermal_resistance_between_cell_base_and_cold_plate,
        single_cold_plate_hl,
        cold_plate_capacity
    )

    total_cold_plate_hl = total_cold_plate_heatloss(single_cold_plate_hl)

    top_cell_temp = top_cell_temperature(heat_g, prev_mid_cell_temp_T2, prev_top_cell_temp,thermal_resistance_between_adjacent_cell_nodes,g,air_expansion_coeff,cell_ambient_temperature,natural_convection_gap_thickness,air_thermal_diffusivity,air_viscosity,single_segment_natural_convection_height,air_thermal_conductivity,total_heat_transfer_area_thickness_gap,natural_convection_gap_width,total_heat_transfer_area_width_gap,single_segment_cell_heat_capacity)

    mid_cell_temp_T2 = mid_cell_temperature_T2(heat_g,top_cell_temp,prev_mid_cell_temp_T2, prev_mid_cell_temp_T3,thermal_resistance_between_adjacent_cell_nodes,single_segment_cell_heat_capacity,g,air_expansion_coeff,cell_ambient_temperature,natural_convection_gap_thickness,air_thermal_diffusivity,air_viscosity,
        single_segment_natural_convection_height,air_thermal_conductivity,total_heat_transfer_area_thickness_gap,natural_convection_gap_width,total_heat_transfer_area_width_gap)
    mid_cell_temp_T3 = mid_cell_temperature_T3(heat_g,mid_cell_temp_T2,prev_mid_cell_temp_T3, prev_mid_cell_temp_T4,thermal_resistance_between_adjacent_cell_nodes,single_segment_cell_heat_capacity,g,air_expansion_coeff,cell_ambient_temperature,natural_convection_gap_thickness,air_thermal_diffusivity,air_viscosity,
        single_segment_natural_convection_height,air_thermal_conductivity,total_heat_transfer_area_thickness_gap,natural_convection_gap_width,total_heat_transfer_area_width_gap)
    mid_cell_temp_T4 = mid_cell_temperature_T4(heat_g,mid_cell_temp_T3,prev_mid_cell_temp_T4, prev_mid_cell_temp_T5,thermal_resistance_between_adjacent_cell_nodes,single_segment_cell_heat_capacity,g,air_expansion_coeff,cell_ambient_temperature,natural_convection_gap_thickness,air_thermal_diffusivity,air_viscosity,
        single_segment_natural_convection_height,air_thermal_conductivity,total_heat_transfer_area_thickness_gap,natural_convection_gap_width,total_heat_transfer_area_width_gap)
    mid_cell_temp_T5 = mid_cell_temperature_T5(heat_g,mid_cell_temp_T4,prev_mid_cell_temp_T5, prev_mid_cell_temp_T6,thermal_resistance_between_adjacent_cell_nodes,single_segment_cell_heat_capacity,g,air_expansion_coeff,cell_ambient_temperature,natural_convection_gap_thickness,air_thermal_diffusivity,air_viscosity,
        single_segment_natural_convection_height,air_thermal_conductivity,total_heat_transfer_area_thickness_gap,natural_convection_gap_width,total_heat_transfer_area_width_gap)
    mid_cell_temp_T6 = mid_cell_temperature_T6(heat_g,mid_cell_temp_T5,prev_mid_cell_temp_T6, prev_mid_cell_temp_T7,thermal_resistance_between_adjacent_cell_nodes,single_segment_cell_heat_capacity,g,air_expansion_coeff,cell_ambient_temperature,natural_convection_gap_thickness,air_thermal_diffusivity,air_viscosity,
        single_segment_natural_convection_height,air_thermal_conductivity,total_heat_transfer_area_thickness_gap,natural_convection_gap_width,total_heat_transfer_area_width_gap)
    mid_cell_temp_T7 = mid_cell_temperature_T7(heat_g,mid_cell_temp_T6,prev_mid_cell_temp_T7, prev_mid_cell_temp_T8,thermal_resistance_between_adjacent_cell_nodes,single_segment_cell_heat_capacity,g,air_expansion_coeff,cell_ambient_temperature,natural_convection_gap_thickness,air_thermal_diffusivity,air_viscosity,
        single_segment_natural_convection_height,air_thermal_conductivity,total_heat_transfer_area_thickness_gap,natural_convection_gap_width,total_heat_transfer_area_width_gap)
    mid_cell_temp_T8 = mid_cell_temperature_T8(heat_g,mid_cell_temp_T7,prev_mid_cell_temp_T8, prev_mid_cell_temp_T9,thermal_resistance_between_adjacent_cell_nodes,single_segment_cell_heat_capacity,g,air_expansion_coeff,cell_ambient_temperature,natural_convection_gap_thickness,air_thermal_diffusivity,air_viscosity,
        single_segment_natural_convection_height,air_thermal_conductivity,total_heat_transfer_area_thickness_gap,natural_convection_gap_width,total_heat_transfer_area_width_gap)
    mid_cell_temp_T9= mid_cell_temperature_T9(heat_g,mid_cell_temp_T8,prev_mid_cell_temp_T9, bottom_cell_temp,thermal_resistance_between_adjacent_cell_nodes,single_segment_cell_heat_capacity,g,air_expansion_coeff,cell_ambient_temperature,natural_convection_gap_thickness,air_thermal_diffusivity,air_viscosity,
        single_segment_natural_convection_height,air_thermal_conductivity,total_heat_transfer_area_thickness_gap,natural_convection_gap_width,total_heat_transfer_area_width_gap)

    bottom_cell_temp = bottom_cell_temperature(
        heat_g,
        mid_cell_temp_T9,
        prev_bottom_cell_temp,
        prev_cold_plate_temp,
        thermal_resistance_between_cell_base_and_cold_plate,
        single_segment_cell_heat_capacity,
        g,
        air_expansion_coeff,
        cell_ambient_temperature,
        natural_convection_gap_thickness,
        air_thermal_diffusivity,
        air_viscosity,
        single_segment_natural_convection_height,
        air_thermal_conductivity,
        total_heat_transfer_area_thickness_gap,
        natural_convection_gap_width,
        total_heat_transfer_area_width_gap
    )
    diff_temp = difference_temperature(bottom_cell_temp, top_cell_temp)

    condensor_inlet_temp = condensor_inlet_temperature(PCS_work_t, environment_temp, charging_time)

    condensor_pres = condensor_pressure(cool_temp, RP)

    condensor_outlet_temp = condensor_outlet_temperature(cool_temp)

    condensor_outlet_etha = condensor_outlet_enthalpy(condensor_outlet_temp, condensor_pres, RP)

    cool_spe_cap = cool_specific_capacity(compressor_inlet_etha, condensor_outlet_etha)

    cool_temp = cool_temperature(prev_compressor_hl, condensor_inlet_temp, prev_cool_temp, prev_comp_work)

    compressor_isen_eff = compressor_isentropic_efficiency(vap_temp, cool_temp)

    cold_plate_re_temp = cold_plate_return_temperature(cold_plate_su_temp,
                                  total_cold_plate_hl,
                                  pump_p,
                                  cold_plate_re_f,
                                  coolant_density,
                                  coolant_specific_heat_capacity)

    # 1️⃣ 水侧质量流量（kg/s）
    m_dot_water = (cold_plate_re_f / 60000.0) * coolant_density

    # 2️⃣ 制冷剂质量流量（第一版：由上一拍冷量反推）
    if prev_cool_spe_cap > 0:
        m_dot_ref = prev_cool_cap / prev_cool_spe_cap
    else:
        m_dot_ref = 0.01  # 避免初始为 0

    # 3️⃣ 解蒸发压力（MPa）
    P_evap = solve_evap_pressure(
        cold_plate_re_temp,
        cold_plate_su_temp,
        m_dot_water,
        coolant_specific_heat_capacity,
        m_dot_ref,
        P_low=0.2,
        P_high=2.0,
        RP=RP
    )

    # 4️⃣ 蒸发压力 → 蒸发温度
    vap_temp = evap_temperature_from_pressure(P_evap, RP)

    # 5️⃣ 蒸发压力作为主变量
    vap_pres = P_evap

    compressor_inlet_temp = compressor_inlet_temperature(vap_temp, compressor_suction_superheat)

    vap_pres = P_evap

    compressor_inlet_etro = compressor_inlet_entropy(compressor_inlet_temp, vap_pres, RP)

    compressor_outlet_etha = compressor_outlet_enthalpy(condensor_pres, compressor_inlet_etro, RP)

    compressor_inlet_etha = compressor_inlet_enthalpy(compressor_inlet_temp, vap_pres, RP)

    compressor_spe_work = compressor_specific_work(compressor_outlet_etha, compressor_inlet_etha)

    comp_work = compressor_work(
        PACK_cooling_t,
        compressor_delay_start_time,
        compressor_running_time_target_temp,
        cold_plate_su_temp,
        target_coolant_temp,
        total_cold_plate_hl,
        cool_spe_cap,
        compressor_spe_work,
        compressor_isen_eff,
        cool_temp,
        condensor_inlet_temp,
        condensor_compressor_power_dissipation_ratio,
        compressor_power_rating,
        prev_comp_work)

    compressor_comp_work = compressor_compression_work(comp_work, compressor_isen_eff)

    cool_cap = cool_capacity(compressor_comp_work, compressor_spe_work, cool_spe_cap)

    compressor_hl = compressor_heatloss(
        cool_cap, 
        condensor_compressor_power_dissipation_ratio,
        compressor_isen_eff, 
        compressor_spe_work, 
        cool_spe_cap,
        )

    prev_PACK_cooling_t = PACK_cooling_t
    prev_comp_work = comp_work
    prev_cool_temp= cool_temp
    prev_cool_cap = cool_cap
    prev_bottom_cell_temp = bottom_cell_temp
    prev_cold_plate_temp = cold_plate_temp
    prev_mid_cell_temp_T2 = mid_cell_temp_T2
    prev_mid_cell_temp_T3 = mid_cell_temp_T3
    prev_mid_cell_temp_T4 = mid_cell_temp_T4
    prev_mid_cell_temp_T5 = mid_cell_temp_T5
    prev_mid_cell_temp_T6 = mid_cell_temp_T6
    prev_mid_cell_temp_T7 = mid_cell_temp_T7
    prev_mid_cell_temp_T8 = mid_cell_temp_T8
    prev_mid_cell_temp_T9 = mid_cell_temp_T9
    prev_top_cell_temp = top_cell_temp
    prev_single_cold_plate_hl = single_cold_plate_hl
    prev_total_cold_plate_hl = total_cold_plate_hl
    prev_cold_plate_su_temp = cold_plate_su_temp
    prev_cold_plate_re_temp = cold_plate_re_temp
    prev_compressor_hl=compressor_hl
    prev_battery_t=battery_t
    prev_cool_spe_cap=cool_spe_cap

    row_data = {
        "t": t,
        "battery_t": battery_t,
        "PCS_work_t": PCS_work_t,
        "PACK_cooling_t": PACK_cooling_t,
        "ELEC_SOC": ELEC_SOC,

        # 冷却回路
        "cold_plate_s_f": cold_plate_s_f,          # 单冷板供水流量 (L/min)
        "cold_plate_re_f": cold_plate_re_f,        # 汇总回水流量 (L/min)
        "m_dot_total": m_dot_total,                # 质量流量 (kg/s)
        "pump_p": pump_p,                          # 泵功 (W)
        "cold_plate_su_temp": cold_plate_su_temp,  # 供水温 (℃)
        "cold_plate_re_temp": cold_plate_re_temp,  # 回水温 (℃)
        "cold_plate_temp": cold_plate_temp,        # 冷板体温 (℃)

        # 冷板换热
        "single_cold_plate_hl": single_cold_plate_hl,       # 单冷板换热 (W)
        "total_cold_plate_hl": total_cold_plate_hl,         # 本步总换热 (W)

        # 电芯温度
        "top_cell_temp": top_cell_temp,
        "mid_cell_temp[2]": mid_cell_temp_T2,
        "mid_cell_temp[3]": mid_cell_temp_T3,
        "mid_cell_temp[4]": mid_cell_temp_T4,
        "mid_cell_temp[5]": mid_cell_temp_T5,
        "mid_cell_temp[6]": mid_cell_temp_T6,
        "mid_cell_temp[7]": mid_cell_temp_T7,
        "mid_cell_temp[8]": mid_cell_temp_T8,
        "mid_cell_temp[9]": mid_cell_temp_T9,  # ← 由原来的 [0] 修正为 [9]
        "bottom_cell_temp": bottom_cell_temp,
        "diff_temp": diff_temp,

        # 发热与热泵侧
        "heat_g": heat_g,
        "vap_temp": vap_temp,
        "cool_temp": cool_temp,
        "compressor_isen_eff": compressor_isen_eff,
        "comp_work": comp_work,
        "compressor_comp_work": compressor_comp_work,
        "cool_spe_cap": cool_spe_cap,
        "compressor_spe_work": compressor_spe_work,
        "cool_cap": cool_cap,
        "compressor_hl": compressor_hl,

        # 冷凝侧
        "condensor_inlet_temp": condensor_inlet_temp,
        "condensor_outlet_temp": condensor_outlet_temp,
        "condensor_pres": condensor_pres,
        "condensor_outlet_etha": condensor_outlet_etha,

        # 压缩机进口
        "compressor_inlet_etro": compressor_inlet_etro,
        "compressor_inlet_temp": compressor_inlet_temp,
        "compressor_inlet_etha": compressor_inlet_etha,

        # 压缩机出口与蒸发侧
        "compressor_outlet_etha": compressor_outlet_etha,
        "vap_pres": vap_pres,
    }

    with open(file_path, mode='a', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=row_data.keys())
        writer.writerow(row_data)  # 🚫 不写表头，直接写数据

    # 调试部分
    vap_temp = trace_value("vap_temp", vap_temp)
    cool_temp = trace_value("cool_temp", cool_temp)
    compressor_isen_eff = trace_value("compressor_isen_eff", compressor_isen_eff)
    compressor_comp_work = trace_value("compressor_comp_work", compressor_comp_work)
    cool_cap = trace_value("cool_cap", cool_cap)
    trace_value("prev_cool_cap", prev_cool_cap)
    trace_value("cold_plate_s_f", cold_plate_s_f)
    trace_value("cold_plate_su_temp", cold_plate_su_temp)
    trace_value("pump_p", pump_p)
    trace_value("total_cold_plate_hl", total_cold_plate_hl)
    trace_value("prev_cold_plate_su_temp", prev_cold_plate_su_temp)
    trace_value("prev_cold_plate_temp", prev_cold_plate_temp)
    trace_value("cool_cap", cool_cap)
    trace_value("total_circulating_water_heat_capacity", total_circulating_water_heat_capacity)
    trace_value("pump_p", pump_p)
    trace_value("total_circulating_water_heat_capacity", total_circulating_water_heat_capacity)
    trace_value("compressor_outlet_enthalpy", compressor_outlet_etha)
    trace_value("compressor_inlet_enthalpy",compressor_inlet_etha)
    trace_value("compressor_compression_work",compressor_comp_work)
    trace_value("compressor_specific_work",compressor_spe_work)
    trace_value("cool_specific_capacity",cool_spe_cap)
    trace_value("cool_capacity",cool_cap)
    trace_value("condensor_compressor_power_dissipation_ratio",condensor_compressor_power_dissipation_ratio)
    trace_value("compressor_isentropic_efficiency",compressor_isen_eff)


