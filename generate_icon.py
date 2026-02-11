"""Generate a professional LocalVault app icon."""
from PIL import Image, ImageDraw
import math

def create_icon():
    sizes = [256, 128, 64, 48, 32, 16]
    images = []
    
    for size in sizes:
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        s = size  # shorthand
        cx, cy = s // 2, s // 2
        
        # --- Rounded square background with gradient feel ---
        # Dark teal base
        pad = max(1, s // 16)
        r = max(2, s // 5)
        draw.rounded_rectangle(
            [pad, pad, s - pad - 1, s - pad - 1],
            radius=r,
            fill=(13, 115, 119),  # #0d7377 teal
            outline=(10, 90, 94),
            width=max(1, s // 64)
        )
        
        # Inner subtle darker rectangle for depth
        inner_pad = max(2, s // 8)
        inner_r = max(2, s // 7)
        draw.rounded_rectangle(
            [inner_pad, inner_pad, s - inner_pad - 1, s - inner_pad - 1],
            radius=inner_r,
            fill=(11, 100, 104),
        )
        
        # --- Shield shape ---
        shield_w = int(s * 0.52)
        shield_h = int(s * 0.58)
        sx = cx - shield_w // 2
        sy = int(s * 0.18)
        
        # Shield body (polygon)
        shield_points = [
            (cx, sy),                                    # top center
            (sx + shield_w, sy + int(shield_h * 0.12)),  # top right
            (sx + shield_w, sy + int(shield_h * 0.55)),  # mid right
            (cx, sy + shield_h),                          # bottom center (point)
            (sx, sy + int(shield_h * 0.55)),              # mid left
            (sx, sy + int(shield_h * 0.12)),              # top left
        ]
        draw.polygon(shield_points, fill=(240, 245, 245), outline=(200, 220, 220))
        
        # --- Lock icon inside shield ---
        lock_w = max(2, int(s * 0.18))
        lock_h = max(2, int(s * 0.14))
        lock_x = cx - lock_w // 2
        lock_y = int(sy + shield_h * 0.38)
        
        # Lock body (rectangle)
        draw.rounded_rectangle(
            [lock_x, lock_y, lock_x + lock_w, lock_y + lock_h],
            radius=max(1, s // 40),
            fill=(13, 115, 119),
        )
        
        # Lock shackle (arc above lock body)
        shackle_w = max(2, int(lock_w * 0.6))
        shackle_h = max(2, int(lock_h * 0.7))
        shackle_x = cx - shackle_w // 2
        shackle_y = lock_y - shackle_h
        shackle_thick = max(1, s // 32)
        
        draw.arc(
            [shackle_x, shackle_y, shackle_x + shackle_w, lock_y + max(1, s//32)],
            start=180, end=0,
            fill=(13, 115, 119),
            width=shackle_thick
        )
        
        # Keyhole dot
        kh_r = max(1, s // 40)
        draw.ellipse(
            [cx - kh_r, lock_y + lock_h // 3 - kh_r,
             cx + kh_r, lock_y + lock_h // 3 + kh_r],
            fill=(240, 245, 245)
        )
        
        images.append(img)
    
    # Save as ICO with multiple sizes
    images[0].save(
        'icon.ico',
        format='ICO',
        sizes=[(s, s) for s in sizes],
        append_images=images[1:]
    )
    print(f"icon.ico created with sizes: {sizes}")

if __name__ == '__main__':
    create_icon()

