import random  # returning randomness (here distance)
import math     # for calculation and tasks related to mathematical concepts 
import matplotlib.pyplot as plt     # for plots and graphs production
import os       # mobile operating system communicator, (used for output folder production here)

# folder creation using os
OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)  # to eleiminate error exist_ok = True

# set of rules provided for sheet
SITE_W, SITE_H = 200, 140       

# size of building allowed
TOWER_A = (30, 20)
TOWER_B = (20, 20)

#distance allowed initialization
MIN_BUILDING_GAP = 15
MIN_BOUNDARY_GAP = 10

# booked space, no building should be in there initialized
PLAZA_SIZE = 40
PLAZA_X = (SITE_W - PLAZA_SIZE) / 2
PLAZA_Y = (SITE_H - PLAZA_SIZE) / 2

# distance check
def rectangles_distance(a, b):
    ax, ay, aw, ah = a      # coordinates and dimensions of building A
    bx, by, bw, bh = b      # same for building B 

    # horizontal check
    if ax + aw < bx:            # A is left of B, 
        dx = bx - (ax + aw)     # distance of A and B
    elif bx + bw < ax:          # B is left of A
        dx = ax - (bx + bw)     # Distance of B and A
    else:
        dx = 0      #overlapping 

    # vertical check
    if ay + ah < by:
        dy = by - (ay + ah)
    elif by + bh < ay:
        dy = ay - (by + bh)
    else:
        dy = 0
    # any of the distance > 0, considered
    if dx == 0: 
        return dy
    if dy == 0: 
        return dx
    return math.sqrt(dx*dx + dy*dy)     # distance as if any diagonal present

def rectangles_overlap(a, b):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    # True if buildings overlap, otherwise false
    return not (ax + aw <= bx or bx + bw <= ax or ay + ah <= by or by + bh <= ay)
    # negation: true if overlap exist otherwise false


def inside_site_limits(building_rect):
    x, y, w, h = building_rect   # dimension defining
    return (x >= MIN_BOUNDARY_GAP and y >= MIN_BOUNDARY_GAP and x + w <= SITE_W - MIN_BOUNDARY_GAP 
            and y + h <= SITE_H - MIN_BOUNDARY_GAP)


def overlaps_central_plaza(building_rect):
    plaza = (PLAZA_X, PLAZA_Y, PLAZA_SIZE, PLAZA_SIZE)
    # recusing back to function to check boundries and check if it overlapping the plaza area
    return rectangles_overlap(building_rect, plaza)

# Generating random pos of buildings
# Take width and height as parameters 
def random_position(w, h):
    # confirming the left and right limit of the building(constraint satisfaction)
    x = random.uniform(MIN_BOUNDARY_GAP, SITE_W - MIN_BOUNDARY_GAP - w)
    y = random.uniform(MIN_BOUNDARY_GAP, SITE_H - MIN_BOUNDARY_GAP - h)
    return (x, y, w, h)

# searching randoms, heruistic search as brute force will not the most optimal in this case.
def generate_layout():
    buildings = []      # buildings possible

    for _ in range(10000):  # simplify randomizing buildings
        if random.random() < 0.5:
            w, h = TOWER_A
            t = "A"
        else:
            w, h = TOWER_B
            t = "B"

        building_rect = random_position(w, h)        # generating the area

        if not inside_site_limits(building_rect):
            continue
        if overlaps_central_plaza(building_rect):
            continue

        done = True       # flag for building placement
        for b in buildings:
            other_rect = (b[0], b[1], b[2], b[3])       # dimensions and tower name a or b
            if rectangles_overlap(building_rect, other_rect): done = False
            if rectangles_distance(building_rect, other_rect) < MIN_BUILDING_GAP: done = False
        if done:
            buildings.append((building_rect[0], building_rect[1], building_rect[2], building_rect[3], t))
        if len(buildings) >= 20:    # limit for buildings
            break
    return buildings

# check the conditions and constraints
def check_rules(buildings):
    results = {}    # storing asnwers in dict

    # Min distance
    done_gap = True   # initializing with true
    for i in range(len(buildings)):
        for j in range(i+1, len(buildings)):
            a = (buildings[i][0], buildings[i][1], buildings[i][2], buildings[i][3])        #dimensions of build A
            b = (buildings[j][0], buildings[j][1], buildings[j][2], buildings[j][3])        # dimension passing for build B

            if rectangles_distance(a, b) < MIN_BUILDING_GAP:     # comparing distance
                done_gap = False
    results["Min distance OK"] = done_gap # final result

    # Neighbor mix
    done_mix = True
    for a in buildings:     # looping the buildings
        if a[4] == "A":     # for towers A
            found = False   # if any tower not found nearby tower A
            for b in buildings:     #for buildinds near B
                if b[4] == "B":     # considering tower B only
                    # centers of towers
                    # proximity measure from the center 
                    ax = a[0] + a[2]/2       
                    ay = a[1] + a[3]/2
                    bx = b[0] + b[2]/2
                    by = b[1] + b[3]/2
                    d = math.sqrt((ax-bx)**2 + (ay-by)**2)
                    if d <= 60:     # as per rectangle in shape checking if it found under 60m.
                        found = True
            if not found:
                done_mix = False

    results["Neighbor mix OK"] = done_mix
    return results

# plotting and visuals
# defining graph
def plot_layout(buildings, filepath, title):
    fig, ax = plt.subplots()
    ax.set_xlim(0, SITE_W)
    ax.set_ylim(0, SITE_H)
    ax.set_aspect("equal")
    # Site visual
    ax.add_patch(plt.Rectangle((0,0), SITE_W, SITE_H, fill=False))
    # plaza 40x40
    ax.add_patch(plt.Rectangle((PLAZA_X, PLAZA_Y), PLAZA_SIZE, PLAZA_SIZE, fill=False))
    # Buildings in map
    for b in buildings:
        x,y,w,h,t = b
        ax.add_patch(plt.Rectangle((x,y), w, h, fill=False))
        ax.text(x+w/2, y+h/2, t, ha="center", va="center")
    ax.set_title(title)
    plt.savefig(filepath, dpi=150, bbox_inches="tight")
    plt.close()

# saving the output reports in output folder creted or existed
report_path = os.path.join(OUTPUT_DIR, "results.txt")
with open(report_path, "w") as report:
    for i in range(2):
        layout = generate_layout()
        rules = check_rules(layout)
        A = sum(1 for b in layout if b[4]=="A")
        B = sum(1 for b in layout if b[4]=="B")
        area = sum(b[2]*b[3] for b in layout)
        text = []
        text.append(f"\nLayout {i+1}")
        text.append(f"Tower A: {A}")
        text.append(f"Tower B: {B}")
        text.append(f"Total area: {area}")
        for k,v in rules.items():
            text.append(f"{k} = {v}")
        # Print to the console
        print("\n".join(text))
        # writing to file
        report.write("\n".join(text))
        report.write("\n" + "-"*40 + "\n")
        # saving image
        img_path = os.path.join(OUTPUT_DIR, f"layout_{i+1}.png")
        plot_layout(layout, img_path, f"Layout {i+1}")

print("\nAll outputs saved in folder:", OUTPUT_DIR)
print("Images + results.txt generated.")
