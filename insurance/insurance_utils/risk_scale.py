import numpy as np
class Policies() : 
    """
    This class defines a policy, what loss ratio it was priced to, loss, etc.
    fields can be numpy arrays
    
    user inputs a numpy array for each attribute (loss ratio, premium, loss likelihood, loss amount)
    
    """
    acceptible_args = ['loss_ratio','premium','loss_likelihood','loss_amount']
    def __init__(self, **kwargs) : 
        for kw in kwargs : 
            if kw in self.acceptible_args : 
                setattr(self, kw, np.array(kwargs[kw]))
            else : 
                raise ValueError(f"Unacceptable value in kwargs : {kw}")
        self.checked = False
    def check_inputs(self) : 
        """
        make sure all inputs have same length
        """
        lens = np.array([len(getattr(self,i)) for i in self.acceptible_args])
        maxlen = max(lens)
        assert (lens==maxlen).all(), "Inconsistent number of inputs"
        self.num_policies = maxlen
        self.checked = True
    def simulate_loss(self) : 
        """
        simulate a single loss for set of policies
        """
        if not self.checked : 
            self.check_inputs()
        coin_flips = np.random.uniform(size=self.num_policies)
        loss_id = lambda thresh, value : 1. if value <= thresh else 0.
        loss_func = np.vectorize(loss_id)
        self.policy_loss = loss_func(self.loss_likelihood, coin_flips)
        claims = (self.policy_loss * self.loss_amount).sum()
        premium = self.premium.sum()
        return claims, premium
    
    def simulate_losses(self, n=1000) : 
        """
        simulate n losses & track loss ratio
        """
        claims, premiums, loss_ratios = np.zeros(n), np.zeros(n), np.zeros(n)
        for i in range(n) : 
            c,p = self.simulate_loss()
            claims[i] = c
            premiums[i] = p
            loss_ratios[i] = c / p
        return claims,premiums,loss_ratios
