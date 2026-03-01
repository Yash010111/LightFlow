import random
import time
import threading
import pygame
import sys
import csv
from datetime import datetime

# CSV Logging Initialization
csv_file_relative = "traffic_data_relative.csv"
csv_file_fixed    = "traffic_data_fixed.csv"

# prepare both files with headers (overwrite existing)
for f in (csv_file_relative, csv_file_fixed):
    with open(f, mode="w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Timestamp", "Green Time", "Vehicles Passed", 
                        "Right Passed", "Down Passed", "Left Passed", "Up Passed",
                        "Avg Waiting Time", "Light State"])

# start in relative mode by default
current_mode = "relative"  # other value is "fixed"
current_csv_file = csv_file_relative


def set_mode(mode: str):
    """Switch logging mode and update CSV target."""
    global current_mode, current_csv_file
    current_mode = mode
    current_csv_file = csv_file_relative if mode == "relative" else csv_file_fixed


def toggle_mode():
    """Toggle between relative and fixed modes."""
    if current_mode == "relative":
        set_mode("fixed")
        print("Switched to FIXED green time (4 sec) mode")
    else:
        set_mode("relative")
        print("Switched to RELATIVE green time mode")


def log_vehicle_data(green_time, vehicles_crossed, direction_vehicles=None, avg_wait_time=0, light_state="green"):
    """Log data into the appropriate CSV file based on current mode."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Default values if direction data not provided
    if direction_vehicles is None:
        direction_vehicles = {'right': 0, 'down': 0, 'left': 0, 'up': 0}
    
    with open(current_csv_file, mode="a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([
            timestamp, 
            green_time, 
            vehicles_crossed,
            direction_vehicles.get('right', 0),
            direction_vehicles.get('down', 0),
            direction_vehicles.get('left', 0),
            direction_vehicles.get('up', 0),
            round(avg_wait_time, 2),
            light_state
        ])

# Default values of signal timers
defaultGreen = {0: 10, 1: 10, 2: 10, 3: 10}
defaultRed = 150
defaultYellow = 2  # Set yellow light duration to 2 seconds globally

signals = []
noOfSignals = 4
currentGreen = 0   # Indicates which signal is green currently
nextGreen = (currentGreen + 1) % noOfSignals    # Indicates which signal will turn green next
currentYellow = 0   # Indicates whether yellow signal is on or off 

speeds = {'car': 2.25, 'bus': 2.8, 'truck': 2.8, 'bike': 2.5}  # average speeds of vehicles

# Coordinates of vehicles' start
x = {'right': [0, 0, 0], 'down': [645, 617, 587], 'left': [1400, 1400, 1400], 'up': [457, 482, 412]}
y = {'right': [348, 370, 398], 'down': [0, 0, 0], 'left': [548, 516, 486], 'up': [800, 800, 800]}

vehicles = {'right': {0: [], 1: [], 2: [], 'crossed': 0}, 'down': {0: [], 1: [], 2: [], 'crossed': 0},
            'left': {0: [], 1: [], 2: [], 'crossed': 0}, 'up': {0: [], 1: [], 2: [], 'crossed': 0}}

# For tracking per-vehicle waiting durations (seconds) between arrival and crossing
import threading
wait_lock = threading.Lock()
recent_waits = []

vehicleTypes = {0: 'car', 1: 'bus', 2: 'truck', 3: 'bike'}
directionNumbers = {0: 'right', 1: 'down', 2: 'left', 3: 'up'}

# Coordinates of signal image, timer, and vehicle count
signalCoods = [(340, 260), (710, 260), (710, 570), (340, 570)]
signalTimerCoods = [(340, 240), (710, 240), (710, 550), (340, 550)]

# Coordinates of stop lines
stopLines = {'right': 310, 'down': 270, 'left': 770, 'up': 635}
defaultStop = {'right': 300, 'down': 260, 'left': 780, 'up': 645}

# Gap between vehicles
stoppingGap = 15    # stopping gap
movingGap = 15      # moving gap

pygame.init()
simulation = pygame.sprite.Group()

class TrafficSignal:
    def __init__(self, red, yellow, green):
        self.red = red
        self.yellow = yellow
        self.green = green
        self.signalText = ""

class Vehicle(pygame.sprite.Sprite):
    def __init__(self, lane, vehicleClass, direction_number, direction):
        pygame.sprite.Sprite.__init__(self)
        self.lane = lane
        self.vehicleClass = vehicleClass
        self.speed = speeds[vehicleClass]
        self.direction_number = direction_number
        self.direction = direction
        self.x = x[direction][lane]
        self.y = y[direction][lane]
        self.crossed = 0
        vehicles[direction][lane].append(self)
        self.index = len(vehicles[direction][lane]) - 1
        # Record arrival time for waiting time calculation
        self.arrival_time = time.time()
        path = "images/" + direction + "/" + vehicleClass + ".png"
        self.image = pygame.image.load(path)

        if len(vehicles[direction][lane]) > 1 and vehicles[direction][lane][self.index - 1].crossed == 0:
            if direction == 'right':
                self.stop = vehicles[direction][lane][self.index - 1].stop - vehicles[direction][lane][self.index - 1].image.get_rect().width - stoppingGap
            elif direction == 'left':
                self.stop = vehicles[direction][lane][self.index - 1].stop + vehicles[direction][lane][self.index - 1].image.get_rect().width + stoppingGap
            elif direction == 'down':
                self.stop= vehicles[direction][lane][self.index - 1].stop - vehicles[direction][lane][self.index - 1].image.get_rect().height - stoppingGap
            elif direction == 'up':
                self.stop = vehicles[direction][lane][self.index - 1].stop + vehicles[direction][lane][self.index - 1].image.get_rect().height + stoppingGap
        else:
            self.stop = defaultStop[direction]

        # Set new starting and stopping coordinate
        if direction == 'right':
            temp = self.image.get_rect().width + stoppingGap    
            x[direction][lane] -= temp
        elif direction == 'left':
            temp = self.image.get_rect().width + stoppingGap
            x[direction][lane] += temp
        elif direction == 'down':
            temp = self.image.get_rect().height + stoppingGap
            y[direction][lane] -= temp
        elif direction == 'up':
            temp = self.image.get_rect().height + stoppingGap
            y[direction][lane] += temp
        simulation.add(self)

    def render(self, screen):
        screen.blit(self.image, (self.x, self.y))

    def move(self):
        if self.direction == 'right':
            if self.crossed == 0 and self.x + self.image.get_rect().width > stopLines[self.direction]:
                self.crossed = 1
                vehicles[self.direction]['crossed'] += 1  # update global count
                try:
                    wait = time.time() - self.arrival_time
                    with wait_lock:
                        recent_waits.append(wait)
                except Exception:
                    pass
            if (self.x + self.image.get_rect().width <= self.stop or self.crossed == 1 or (currentGreen == 0)) and (self.index == 0 or self.x + self.image.get_rect().width < (vehicles[self.direction][self.lane][self.index - 1].x - movingGap)):
                self.x += self.speed  # move the vehicle
        elif self.direction == 'down':
            if self.crossed == 0 and self.y + self.image.get_rect().height > stopLines[self.direction]:
                self.crossed = 1
                vehicles[self.direction]['crossed'] += 1
                try:
                    wait = time.time() - self.arrival_time
                    with wait_lock:
                        recent_waits.append(wait)
                except Exception:
                    pass
            if (self.y + self.image.get_rect().height <= self.stop or self.crossed == 1 or (currentGreen == 1)) and (self.index == 0 or self.y + self.image.get_rect().height < (vehicles[self.direction][self.lane][self.index - 1].y - movingGap)):
                self.y += self.speed
        elif self.direction == 'left':
            if self.crossed == 0 and self.x < stopLines[self.direction]:
                self.crossed = 1
                vehicles[self.direction]['crossed'] += 1
                try:
                    wait = time.time() - self.arrival_time
                    with wait_lock:
                        recent_waits.append(wait)
                except Exception:
                    pass
            if (self.x >= self.stop or self.crossed == 1 or (currentGreen == 2)) and (self.index == 0 or self.x > (vehicles[self.direction][self.lane][self.index - 1].x + vehicles[self.direction][self.lane][self.index - 1].image.get_rect().width + movingGap)):
                self.x -= self.speed   
        elif self.direction == 'up':
            if self.crossed == 0 and self.y < stopLines[self.direction]:
                self.crossed = 1
                vehicles[self.direction]['crossed'] += 1
                try:
                    wait = time.time() - self.arrival_time
                    with wait_lock:
                        recent_waits.append(wait)
                except Exception:
                    pass
            if (self.y >= self.stop or self.crossed == 1 or (currentGreen == 3)) and (self.index == 0 or self.y > (vehicles[self.direction][self.lane][self.index - 1].y + vehicles[self.direction][self.lane][self.index - 1].image.get_rect().height + movingGap)):
                self.y -= self.speed

def calculate_green_time(waiting_vehicles):
    """Calculate green time based on the number of waiting vehicles (improved algorithm)."""
    # Minimum 2 seconds to ensure vehicles can pass through
    # Scales up with traffic density
    if waiting_vehicles == 0:
        return 0  # Minimum time - vehicles still arriving
    elif waiting_vehicles <= 2:
        return 1  # 2 seconds for very light traffic
    elif waiting_vehicles <= 4:
        return 2  # 3 seconds for light traffic
    elif waiting_vehicles <= 6:
        return 3  # 4 seconds for moderate traffic
    elif waiting_vehicles <= 8:
        return 4  # 5 seconds for heavy traffic
    else:
        return 5  # 6 seconds for very heavy traffic (beats fixed 5-second mode)

# Initialization of signals with default values
def initialize():
    ts1 = TrafficSignal(0, defaultYellow, defaultGreen[0])
    signals.append(ts1)
    ts2 = TrafficSignal(ts1.red + ts1.yellow + ts1.green, defaultYellow, defaultGreen[1])
    signals.append(ts2)
    ts3 = TrafficSignal(defaultRed, defaultYellow, defaultGreen[2])
    signals.append(ts3)
    ts4 = TrafficSignal(defaultRed, defaultYellow, defaultGreen[3])
    signals.append(ts4)
    repeat()

def repeat():
    global currentGreen, currentYellow, nextGreen
    while True:
        # Count waiting vehicles at the current green signal
        waiting_vehicles = sum(len(vehicles[directionNumbers[currentGreen ]][lane]) for lane in range(3))

        # Determine green time based on mode
        if current_mode == "relative":
            green_time = calculate_green_time(waiting_vehicles)
        else:
            green_time = 5  # fixed duration
        signals[currentGreen].green = green_time

        # reset crossed count for this direction before green phase begins
        vehicles[directionNumbers[currentGreen]]['crossed'] = 0

        while signals[currentGreen].green > 0:  # while the timer of current green signal is not zero
            updateValues()
            time.sleep(1)

        currentYellow = 1  # set yellow signal on
        # log green time and number of vehicles crossed during this green phase
        crossed_count = vehicles[directionNumbers[currentGreen]]['crossed']
        
        # Collect direction-wise vehicles data
        direction_data = {}
        for direction in ['right', 'down', 'left', 'up']:
            if direction == directionNumbers[currentGreen]:
                direction_data[direction] = crossed_count  # This direction just had green
            else:
                direction_data[direction] = sum(len(vehicles[direction][lane]) for lane in range(3))
        
        # compute average waiting time from recent_waits and clear the list
        with wait_lock:
            if len(recent_waits) > 0:
                avg_wait_time = sum(recent_waits) / len(recent_waits)
            else:
                avg_wait_time = 0
            recent_waits.clear()
        
        log_vehicle_data(green_time, crossed_count, direction_data, avg_wait_time=avg_wait_time, light_state="green")
        # reset stop coordinates of lanes and vehicles 
        for i in range(0, 3):
            for vehicle in vehicles[directionNumbers[currentGreen]][i]:
                vehicle.stop = defaultStop[directionNumbers[currentGreen]]

        while signals[currentGreen].yellow > 0:  # while the timer of current yellow signal is not zero
            updateValues()
            time.sleep(1)

        currentYellow = 0  # set yellow signal off

        # reset all signal times of current signal to default times
        signals[currentGreen].yellow = defaultYellow
        signals[currentGreen].red = defaultRed

        currentGreen = nextGreen  # set next signal as green signal
        nextGreen = (currentGreen + 1) % noOfSignals  # set next green signal
        signals[nextGreen].red = signals[currentGreen].yellow + signals[currentGreen].green  # set the red time of next to next signal

# Update values of the signal timers after every second
def updateValues():
    for i in range(0, noOfSignals):
        if i == currentGreen:
            if currentYellow == 0:
                signals[i].green -= 1
            else:
                signals[i].yellow -= 1
        else:
            signals[i].red -= 1

# Generating vehicles in the simulation
def generateVehicles():
    while True:
        vehicle_type = random.randint(0, 3)
        lane_number = random.randint(0, 2)
        temp = random.randint(0, 99)
        
        # 70% chance for horizontal road (left/right), 30% for vertical road (up/down)
        if random.random() < 0.7:
            direction_number = random.choice([0, 2])  # 0=right, 2=left (horizontal)
        else:
            direction_number = random.choice([1, 3])  # 1=down, 3=up (vertical)
        
        Vehicle(lane_number, vehicleTypes[vehicle_type], direction_number, directionNumbers[direction_number])
        time.sleep(1)  # Adjust the sleep time based on traffic conditions

class Main:
    def __init__(self):
        # start initialization thread
        thread1 = threading.Thread(name="initialization", target=initialize, args=())
        thread1.daemon = True
        thread1.start()

        # Colours 
        self.black = (0, 0, 0)
        self.white = (255, 255, 255)

        # Screensize 
        self.screenWidth = 1400
        self.screenHeight = 800
        self.screenSize = (self.screenWidth, self.screenHeight)

        # Setting background image i.e. image of intersection
        self.background = pygame.image.load('images/bg2.png')

        self.screen = pygame.display.set_mode(self.screenSize)
        pygame.display.set_caption("SIMULATION")

        # Loading signal images and font
        self.redSignal = pygame.image.load('images/signals/red.png')
        self.yellowSignal = pygame.image.load('images/signals/yellow.png')
        self.greenSignal = pygame.image.load('images/signals/green.png')
        self.font = pygame.font.Font(None, 30)

        # define button rect once
        self.button_rect = pygame.Rect(10, 10, 300, 30)

        # start vehicle generator thread
        thread2 = threading.Thread(name="generateVehicles", target=generateVehicles, args=())
        thread2.daemon = True
        thread2.start()

        # enter main loop
        self.run()

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    sys.exit()
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if self.button_rect.collidepoint(event.pos):
                        toggle_mode()

            self.screen.blit(self.background, (0, 0))  # display background in simulation

            # draw mode toggle button
            button_color = (70, 130, 180)
            self.button_rect = pygame.Rect(10, 10, 300, 30)
            pygame.draw.rect(self.screen, button_color, self.button_rect)
            mode_label = "Mode: RELATIVE" if current_mode == "relative" else "Mode: FIXED"
            button_text = self.font.render(mode_label + "  (click to toggle)", True, self.white, self.black)
            self.screen.blit(button_text, (15, 12))

            for i in range(0, noOfSignals):  # display signal and set timer according to current status: green, yellow, or red
                if i == currentGreen:
                    if currentYellow == 1:
                        signals[i].signalText = signals[i].yellow
                        self.screen.blit(self.yellowSignal, signalCoods[i])
                    else:
                        signals[i].signalText = signals[i].green
                        self.screen.blit(self.greenSignal, signalCoods[i])
                else:
                    if signals[i].red <= 10:
                        signals[i].signalText = signals[i].red
                    else:
                        signals[i].signalText = "---"
                    self.screen.blit(self.redSignal, signalCoods[i])
            signalTexts = ["", "", "", ""]

            # display signal timer
            for i in range(0, noOfSignals):
                signalTexts[i] = self.font.render(str(signals[i].signalText), True, self.white, self.black)
                self.screen.blit(signalTexts[i], signalTimerCoods[i])

            # display the vehicles
            for vehicle in simulation:
                vehicle.move()
                vehicle.render(self.screen)  # Render the vehicle on the screen

            pygame.display.update()

if __name__ == "__main__":
    Main()