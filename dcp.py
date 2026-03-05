# dcp.py

import cv2
import numpy as np


def get_dark_channel(img, window_size=15):
    min_channel = np.min(img, axis=2)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (window_size, window_size))
    dark = cv2.erode(min_channel, kernel)
    return dark


def estimate_atmospheric_light(img, dark_channel):
    h, w = dark_channel.shape
    num_pixels = h * w
    num_brightest = int(max(num_pixels * 0.001, 1))

    dark_vec = dark_channel.reshape(num_pixels)
    img_vec = img.reshape(num_pixels, 3)

    indices = dark_vec.argsort()[-num_brightest:]
    atmospheric_light = np.mean(img_vec[indices], axis=0)

    return atmospheric_light


def estimate_transmission(img, A, omega=0.95, window_size=15):
    norm_img = img / A
    dark_channel = get_dark_channel(norm_img, window_size)
    transmission = 1 - omega * dark_channel
    return transmission


def guided_filter(I, p, radius=60, eps=1e-3):
    """
    Guided filter for edge-preserving smoothing of the transmission map.

    I: guidance image (grayscale, float32, [0,1])
    p: filtering input (transmission map, float32)
    radius: window radius
    eps: regularization parameter (controls smoothness)

    return: refined output q
    """
    ksize = (2 * radius + 1, 2 * radius + 1)

    mean_I = cv2.boxFilter(I, ddepth=-1, ksize=ksize)
    mean_p = cv2.boxFilter(p, ddepth=-1, ksize=ksize)
    mean_Ip = cv2.boxFilter(I * p, ddepth=-1, ksize=ksize)
    cov_Ip = mean_Ip - mean_I * mean_p

    mean_II = cv2.boxFilter(I * I, ddepth=-1, ksize=ksize)
    var_I = mean_II - mean_I * mean_I

    a = cov_Ip / (var_I + eps)
    b = mean_p - a * mean_I

    mean_a = cv2.boxFilter(a, ddepth=-1, ksize=ksize)
    mean_b = cv2.boxFilter(b, ddepth=-1, ksize=ksize)

    q = mean_a * I + mean_b
    return q


def recover_image(img, A, transmission, t0=0.1):
    transmission = np.maximum(transmission, t0)
    J = (img - A) / transmission[:, :, None] + A
    J = np.clip(J, 0, 1)
    return J


def run_dcp(frame):
    """
    frame: BGR image in range [0,255]
    return: dehazed_image, A, transmission
    """
    img = frame.astype(np.float32) / 255.0

    dark = get_dark_channel(img)
    A = estimate_atmospheric_light(img, dark)
    transmission = estimate_transmission(img, A)

    # Refine transmission map using guided filter
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    transmission = guided_filter(gray, transmission.astype(np.float32), radius=60, eps=1e-3)

    J = recover_image(img, A, transmission)

    return (J * 255).astype(np.uint8), A, transmission