from controller import Robot, DistanceSensor, Motor
import numpy as np

# Constants
TIME_STEP = 64
MAX_SPEED = 6.28

# Robot instance and timestep
robot = Robot()
timestep = int(robot.getBasicTimeStep())

# States
states = ['forward', 'turn_right', 'turn_left', 'avoid_obstacle', 'search_line']
current_state = states[0]

# State Transition Counters
counter = 0
TURN_DURATION = 8
SEARCH_DURATION = 20
AVOIDANCE_TURN_DURATION = 15
AVOIDANCE_FORWARD_DURATION = 20

# Speed Variables
FORWARD_SPEED = MAX_SPEED * 0.8
TURN_SPEED = MAX_SPEED * 0.6
SEARCH_SPEED = MAX_SPEED * 0.4

# Search Direction Toggle
search_direction = 1

# Initialize devices (distance sensors, ground sensors, motors)
ps = []
psNames = ['ps0', 'ps7']
for name in psNames:
    sensor = robot.getDevice(name)
    sensor.enable(timestep)
    ps.append(sensor)

gs = []
gsNames = ['gs0', 'gs1', 'gs2']
for name in gsNames:
    sensor = robot.getDevice(name)
    sensor.enable(timestep)
    gs.append(sensor)

leftMotor = robot.getDevice('left wheel motor')
rightMotor = robot.getDevice('right wheel motor')
leftMotor.setPosition(float('inf'))
rightMotor.setPosition(float('inf'))
leftMotor.setVelocity(0.0)
rightMotor.setVelocity(0.0)

# Main loop
while robot.step(timestep) != -1:

    print(current_state)

    # Update sensor readings
    psValues = [sensor.getValue() for sensor in ps]
    gsValues = [sensor.getValue() for sensor in gs]

    # Process sensor data
    line_right = gsValues[0] > 600
    line_left = gsValues[2] > 600
    obstacle_detected = psValues[0] > 100 or psValues[1] > 100

    # State-Specific Actions and Transitions
    if current_state == 'forward':
        leftSpeed = FORWARD_SPEED
        rightSpeed = FORWARD_SPEED

        if obstacle_detected:
            current_state = 'avoid_obstacle'
            counter = 0
        elif line_right and not line_left:
            current_state = 'turn_right'
            counter = 0
        elif line_left and not line_right:
            current_state = 'turn_left'
            counter = 0

    elif current_state == 'turn_right':
        leftSpeed = TURN_SPEED
        rightSpeed = -TURN_SPEED
        if counter >= TURN_DURATION or (line_right and line_left):  
            current_state = 'forward'
            counter = 0

    elif current_state == 'turn_left':  
        leftSpeed = -TURN_SPEED
        rightSpeed = TURN_SPEED
        if counter >= TURN_DURATION or (line_right and line_left):
            current_state = 'forward'
            counter = 0

    elif current_state == 'avoid_obstacle':
        if counter < AVOIDANCE_TURN_DURATION:
            leftSpeed = 0.6 * MAX_SPEED
            rightSpeed = -0.6 * MAX_SPEED
        elif counter < AVOIDANCE_TURN_DURATION + AVOIDANCE_FORWARD_DURATION:
            leftSpeed = 0.6 * MAX_SPEED
            rightSpeed = 0.6 * MAX_SPEED
        elif counter < 2 * AVOIDANCE_TURN_DURATION + AVOIDANCE_FORWARD_DURATION:
            leftSpeed = -0.6 * MAX_SPEED
            rightSpeed = 0.6 * MAX_SPEED
        else:
            # Check for line after avoidance maneuver
            if not line_right and not line_left: # no_gs_detected
                current_state = 'search_line'
            elif line_right and line_left: # both_gs_detected
                current_state = 'forward'
            elif line_left and not line_right:  # left_gs_detected
                current_state = 'turn_left'
            elif line_right and not line_left: # right_gs_detected
                current_state = 'turn_right'
            counter = 0

    elif current_state == 'search_line':
        leftSpeed = SEARCH_SPEED * search_direction
        rightSpeed = -SEARCH_SPEED * search_direction
        if line_right or line_left:
            current_state = 'forward'
            counter = 0
        elif counter >= SEARCH_DURATION:
            search_direction *= -1
            counter = 0

    # Update Counter and Motor Speeds
    counter += 1
    leftMotor.setVelocity(leftSpeed)
    rightMotor.setVelocity(rightSpeed)
