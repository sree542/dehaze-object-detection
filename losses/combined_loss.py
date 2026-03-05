class CombinedDehazeLoss:
    def __init__(self, l1, ssim, perceptual, temporal,
                 w_l1=1.0, w_ssim=1.0, w_perc=0.1, w_temp=0.5):
        self.l1 = l1
        self.ssim = ssim
        self.perc = perceptual
        self.temp = temporal

        self.w_l1 = w_l1
        self.w_ssim = w_ssim
        self.w_perc = w_perc
        self.w_temp = w_temp

    def __call__(self, pred, target):
        loss = 0.0
        loss += self.w_l1 * self.l1(pred, target)
        loss += self.w_ssim * self.ssim(pred, target)
        loss += self.w_perc * self.perc(pred, target)
        loss += self.w_temp * self.temp(pred, target)
        return loss
