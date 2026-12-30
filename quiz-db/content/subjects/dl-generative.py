from helpers import mcq, tf, out, fill, lesson

SUBJECT = "dl-generative"

TOPICS = [
    ("generative-idea", "What generative means"),
    ("autoencoder", "The autoencoder and its bottleneck"),
    ("ae-variants", "Denoising and sparse autoencoders, anomaly detection"),
    ("latent-space", "Latent spaces"),
    ("vae", "The variational autoencoder (VAE)"),
    ("gan", "GANs: generator and discriminator"),
    ("gan-failures", "GAN failure modes"),
    ("diffusion", "Diffusion in outline"),
    ("evaluation", "Evaluating generated samples"),
    ("choosing", "Choosing among the families"),
]

LESSONS = {
    "generative-idea": lesson(
        "A classifier answers a question about an example. A generative model does a different job: it learns "
        "what the examples themselves look like, so that it can produce new ones.",
        ["A generative model learns the distribution of the data: which examples are common, which are rare and which never occur.",
         "Sampling means drawing a new example from that learned distribution. Fresh random numbers go in, so each draw differs.",
         "No labels are needed: the examples themselves are the training signal.",
         "A conditional generative model also takes a request, such as a class or a caption, and samples an example that fits it.",
         "The output has thousands of values that must agree with each other, which is why generating is harder than predicting one label."],
        example="""
import random
random.seed(0)
rolls = [6, 6, 1, 6, 3, 6, 6, 2]      # the training data
p_six = rolls.count(6) / len(rolls)   # the learned "model"
print(p_six)                          # 0.625
# sampling: a new roll that is a six with that chance
new = "six" if random.random() < p_six else "other"
print(new in ("six", "other"))        # True
""",
        trap="Judging a generative model by whether it can reproduce its training examples. Copying is memorising. "
             "The goal is new examples that could have come from the same source."),
    "autoencoder": lesson(
        "An autoencoder is a network trained to output its own input. That sounds pointless until the middle is "
        "made narrow: then it has to learn what matters in the data.",
        ["The encoder maps the input to a short vector called the code. The decoder maps the code back to something shaped like the input.",
         "The loss is the reconstruction error, for example the mean squared difference between the input and the output. The input is its own target.",
         "The narrow code is the bottleneck. Squeezing through it forces the network to keep the patterns that most inputs share.",
         "With a code as wide as the input and nothing else to stop it, the network can copy the input through and learn nothing useful.",
         "An autoencoder is tuned to its training data: it rebuilds that kind of input best and usually does worse on inputs that look very different."],
        example="""
import torch, torch.nn as nn
enc = nn.Linear(20, 3)       # 20 inputs -> code of 3
dec = nn.Linear(3, 20)       # code of 3 -> 20 outputs
x = torch.zeros(5, 20)       # a batch of 5 rows
code = enc(x)
print(tuple(code.shape))         # (5, 3)
print(tuple(dec(code).shape))    # (5, 20)
""",
        trap="Reading a low reconstruction error as proof of good features. A wide code, or a very powerful encoder "
             "and decoder, can reach a low error by copying or memorising."),
    "ae-variants": lesson(
        "A narrow code is one way to stop an autoencoder from copying. Two others are to corrupt the input or to "
        "limit how many code units may be active. The rebuild error also makes a handy alarm.",
        ["A denoising autoencoder gets a corrupted input and must output the clean original, so copying the input cannot give a low loss.",
         "A sparse autoencoder adds a penalty on the code's activity, so only a few code units are active for any one input.",
         "For anomaly detection, train on normal data only. An input that is rebuilt badly is unlike the training data and gets flagged.",
         "The alarm threshold comes from the errors of held-out normal data, for example a high percentile of them.",
         "The alarm fails when the autoencoder rebuilds anomalies well too, which happens if they were in the training data or are simple to rebuild."],
        example="""
import numpy as np
x = np.array([5.0, 5.0, 5.0])        # normal reading
odd = np.array([5.0, 9.0, 5.0])      # one sensor jumps
x_hat = np.array([5.0, 5.0, 5.0])    # rebuilt as "normal"
score = lambda v: float(((v - x_hat) ** 2).mean())
print(score(x))                      # 0.0
print(round(score(odd), 2))          # 5.33
""",
        trap="Assuming every anomaly has a high reconstruction error. A flexible autoencoder can rebuild inputs it "
             "has never seen, so check the score on known anomalies before trusting it."),
    "latent-space": lesson(
        "Every input an autoencoder sees becomes a point: its code. The set of all possible codes is the latent "
        "space, and moving around in it is how generative models edit and blend.",
        ["Latent means hidden: the code is not in the data, the network invents it. Similar inputs tend to get nearby codes.",
         "Interpolating means decoding points on the line between two codes. In a well-organised space the outputs change smoothly from one input to the other.",
         "Blending the pixels of two images gives a see-through overlay of both. Blending their codes and decoding can give a believable in-between image.",
         "A plain autoencoder is trained only on the codes of real inputs. Regions between and around them are holes where the decoder was never trained.",
         "To generate, you need a rule for picking codes. A plain autoencoder gives none, which is the gap the VAE fills."],
        example="""
import numpy as np
a = np.array([1.0, 1.0])     # code of image A
b = np.array([5.0, 3.0])     # code of image B
for t in (0.0, 0.5, 1.0):
    print(((1 - t) * a + t * b).tolist())
# [1.0, 1.0]
# [3.0, 2.0]
# [5.0, 3.0]
""",
        trap="Decoding a random code from a plain autoencoder and expecting a realistic sample. Most random codes "
             "land in holes, and the decoder's output there is not meaningful."),
    "vae": lesson(
        "A variational autoencoder (VAE) is an autoencoder rebuilt so that its latent space has no holes. You can "
        "then draw a random code, decode it and get a believable new sample.",
        ["The encoder outputs a distribution for each input: a mean and a spread per code dimension. The code is sampled from it.",
         "The loss has two parts: a reconstruction term (rebuild the input well) and a KL term (keep each code distribution close to a standard normal).",
         "The KL term is zero when the mean is 0 and the spread is 1, and grows as they move away. It packs the codes together and fills the gaps.",
         "The reparameterisation trick writes the sample as `z = mu + sigma * eps`, with `eps` random. Gradients can then reach `mu` and `sigma`.",
         "To generate, draw `z` from a standard normal and run the decoder alone. Samples tend to look blurry."],
        example="""
import numpy as np
mu, sigma = np.array([3.0, 0.0]), np.array([0.1, 1.0])
eps = np.array([1.0, -1.0])      # the random part
print((mu + sigma * eps).tolist())    # [3.1, -1.0]
kl = 0.5 * (mu**2 + sigma**2 - 1 - np.log(sigma**2))
print(kl.round(2).tolist())           # [6.31, 0.0]
""",
        trap="Thinking the KL term is a nuisance to switch off. Without it the encoder shrinks every spread towards "
             "zero and you are back to a plain autoencoder with holes in its latent space."),
    "gan": lesson(
        "A generative adversarial network (GAN) learns to generate by playing two networks against each other, "
        "with no reconstruction loss at all.",
        ["The generator turns a random noise vector into a fake sample. The discriminator outputs the probability that a sample is real.",
         "The discriminator is trained as a classifier: real samples should score near 1 and generated ones near 0.",
         "The generator is trained to make the discriminator score its fakes as real. Its only teacher is the gradient that flows back through the discriminator.",
         "Training alternates: update the discriminator with the generator fixed, then the generator with the discriminator fixed.",
         "When the fakes are as good as real data, the discriminator can do no better than answer 0.5 everywhere. Afterwards only the generator is kept."],
        example="""
import math
d_real, d_fake = 0.7, 0.4      # discriminator's outputs
d_loss = -math.log(d_real) - math.log(1 - d_fake)
g_loss = -math.log(d_fake)     # generator wants d_fake high
print(round(d_loss, 2))        # 0.87
print(round(g_loss, 2))        # 0.92
""",
        trap="Expecting both losses to fall together as in ordinary training. One network's gain is the other's "
             "loss, so the two losses push against each other and neither is a progress bar."),
    "gan-failures": lesson(
        "GANs can make sharp samples, but the two-player training goes wrong in a few well-known ways. Knowing "
        "them by sight saves days of confused debugging.",
        ["Mode collapse: the generator makes only a few kinds of sample, because a few convincing outputs are enough to fool the discriminator.",
         "A discriminator that wins too early is certain about every fake, its output goes flat, and the generator gets almost no gradient.",
         "Two networks chasing each other can circle or diverge without settling, unlike one loss going downhill.",
         "A GAN gives no likelihood for held-out data, so there is no validation loss to watch. People look at samples and compute sample-based scores.",
         "Since the losses mislead, keep a few noise vectors fixed and watch what they turn into as training goes on."],
        example="""
healthy            : samples vary, D accuracy in the middle
mode collapse      : samples nearly identical, look sharp
D wins too early   : D loss near 0, G loss climbs, G stuck
oscillation        : sample style flips back and forth

D = discriminator, G = generator
""",
        lang="text",
        trap="Treating a falling generator loss as progress. It only says the current discriminator is being "
             "fooled, which also happens when the discriminator is weak or the generator has collapsed."),
    "diffusion": lesson(
        "A diffusion model learns to generate by learning to clean up noise. The idea is simple, training is "
        "steady, and the price is paid when sampling.",
        ["The forward process adds a little Gaussian noise to a training example at each of many steps until only noise remains. It has nothing to learn.",
         "A network is trained to undo it: given a noisy example and the step number, predict the noise that was added.",
         "Training is ordinary regression with a fixed target, with no second network to balance, which is why it is stable.",
         "To sample, start from pure noise and apply the network again and again, removing a little noise each time.",
         "One sample costs many network calls, so sampling is much slower than a single pass through a GAN or a VAE decoder."],
        example="""
forward (fixed, no learning):
  x0 --+noise--> x1 --+noise--> ... --+noise--> xT
 image                                     pure noise

reverse (learned, used to sample):
  xT --denoise--> ... --denoise--> x1 --denoise--> x0
""",
        lang="text",
        trap="Thinking sampling starts from a training image. It starts from fresh random noise; the training "
             "images are used only to teach the network how to denoise."),
    "evaluation": lesson(
        "A generated sample has no single right answer to compare with, so accuracy does not apply. Evaluation "
        "asks two questions about a whole set of samples.",
        ["Fidelity asks whether each sample looks like real data. Diversity asks whether the samples cover the variety of the real data.",
         "Both are needed: one perfect image repeated has high fidelity and no diversity; random noise is varied and has no fidelity.",
         "FID is a distance between the feature statistics (mean and covariance) of a real set and a generated set, from a pretrained network. Lower is closer.",
         "People are still asked to judge, in blind and shuffled comparisons, because automatic scores miss things that viewers notice.",
         "A memorisation check compares each sample with its nearest training examples. Copies score well on other measures and are still a failure."],
        example="""
import numpy as np
real = np.array([2.0, 4.0, 6.0])    # one feature, real set
fake = np.array([4.0, 4.0, 4.0])    # same mean, no spread
gap_mean = (real.mean() - fake.mean()) ** 2
gap_std = (real.std() - fake.std()) ** 2
print(float(gap_mean))                # 0.0
print(round(float(gap_std), 2))       # 2.67
""",
        trap="Comparing two FID numbers computed with different sample counts or different feature networks. The "
             "score depends on both, so only like-for-like numbers can be compared."),
    "choosing": lesson(
        "VAEs, GANs and diffusion models make different trade-offs. Choosing between them means deciding which "
        "of quality, coverage, speed and ease of training you can give up.",
        ["A VAE trains stably, samples in one pass, has an encoder and gives a bound on the likelihood, but its samples tend to be blurry.",
         "A GAN samples in one pass and can be very sharp, but training is unstable and it may cover only part of the data.",
         "A diffusion model trains stably and tends to cover the data well with high quality, but sampling takes many network calls.",
         "A plain GAN has no encoder and no likelihood, so it cannot by itself give the code of an existing input or score how likely an input is.",
         "The families can be combined, for example by running diffusion inside the small latent space of an autoencoder to cut the cost."],
        example="""
           one-pass   stable     sharp     covers  encoder
           sampling   training   samples   data    built in
VAE          yes        yes       less      yes      yes
GAN          yes        no        yes       risky    no
diffusion    no         yes       yes       yes      no

(typical tendencies, not guarantees)
""",
        lang="text",
        trap="Asking which family is best. Each one gives something up, so start from the constraint that cannot "
             "move, such as response time or coverage of rare cases, and pick from there."),
}

QUESTIONS = [
    # ------------------------------------------------------------ generative-idea
    mcq("A classifier takes an image in and gives a label out. What does an unconditional image generator, "
        "one that takes no request, take in and give out when it makes a new image?",
        ["Random numbers in, a whole image out",
         "An image in, a class label out",
         "A training image in, a copy of it out",
         "A label in, a probability out"], 0,
        "Something has to make each new image different from the last one.",
        "A generator turns a vector of random numbers into a full image. The randomness is what makes every draw "
        "different; the learned weights are what make every draw look like the training data.",
        diagram="""
 classifier:   image  ->  [ model ]  ->  "cat"
 generator :   noise  ->  [ model ]  ->  image
""",
        topic="generative-idea", level=1),
    tf("A generative model of photos can be trained only if a person has first written a label for every photo.", False,
       "What is the model asked to imitate: the labels or the photos?",
       "The model learns what the photos themselves look like, so the photos are the training signal. Labels are "
       "needed only when you want to steer the output, for example 'draw a cat'.",
       topic="generative-idea", level=1),
    out("""
data = list("HHTHHHTH")          # eight recorded coin tosses
p_heads = data.count("H") / len(data)
print(p_heads)
""",
        ["0.75", "0.25", "6", "0.5"], 0,
        "Count the H letters, then divide by how many tosses there are.",
        "Six of the eight tosses are heads, so the model's estimate is 6 / 8 = 0.75. To generate a new toss it "
        "would say heads with probability 0.75. Learn the distribution, then sample from it: that is generative "
        "modelling at its smallest.",
        question="The smallest generative model: learn how often each outcome happens, then draw new outcomes "
                 "with those odds. What does it learn for heads?",
        topic="generative-idea", level=1),
    fill("A generative model that takes a request, such as a class label or a caption, and produces a sample "
         "that fits it is called a _____ generative model.", "conditional",
         "In probability, p(x | y) is read as the probability of x under a given y. What is that kind of probability called?",
         "A conditional generative model samples from p(x | request): images of a cat, speech for a given sentence. "
         "An unconditional one samples from p(x) with no say over what comes out.",
         topic="generative-idea", level=2),
    out("""
import numpy as np
heights = np.array([150.0, 170.0])        # training data, in cm
mu, sigma = heights.mean(), heights.std()
eps = np.array([-1.0, 0.0, 2.0])          # three fixed "random" draws
print((mu + sigma * eps).tolist())
""",
        ["[150.0, 160.0, 180.0]", "[150.0, 170.0, 170.0]", "[159.0, 160.0, 162.0]", "[140.0, 160.0, 200.0]"], 0,
        "The mean of the two heights is 160. How far is each height from it?",
        "The mean is 160 and the standard deviation is 10, so the draws are 160 - 10, 160 and 160 + 20. Notice that "
        "160 and 180 were never in the training data: a generative model produces new values that fit the "
        "learned distribution, not copies.",
        question="A bell curve is fitted to two heights and then sampled. What does this print?",
        topic="generative-idea", level=2),
    mcq("Some generative models can only produce samples. Others can also give a number saying how probable a "
        "given input is under the model. Which job makes direct use of that second ability?",
        ["Flagging an input as unlike the training data",
         "Producing a large batch of brand-new samples",
         "Blending two generated samples into a third one",
         "Steering a sample with a class label or a caption"], 0,
        "Three of the jobs only ever run the model forwards to make something.",
        "Scoring how likely a given input is lets you flag improbable inputs. A model that only samples has no way "
        "to answer 'how likely is this one?', though it can generate, blend and be conditioned.",
        topic="generative-idea", level=3),
    tf("A generative model that outputs exact copies of its training images, and nothing else, has reached the "
       "goal of generative modelling.", False,
       "Would such a model be any more useful than a folder of the training images?",
       "The goal is new samples from the same distribution as the data. A model that only replays its training "
       "set has memorised, and it can also leak private or copyrighted training examples.",
       analogy="A music student who can only replay the recordings she practised has memorised. A musician can "
               "play a new tune in the same style.",
       topic="generative-idea", level=3),
    mcq("Maximum-likelihood training gives a huge loss whenever the model assigns almost zero probability to a "
        "real training example. What behaviour does that push a generative model towards?",
        ["Covering all the data, even if some samples are poor",
         "Dropping rare kinds of data to perfect the common kinds",
         "Copying the single most common training example",
         "Giving every possible input the same probability"], 0,
        "Which mistake is punished: leaving real data out, or putting some probability where there is no data?",
        "Log-likelihood goes to minus infinity if a real example gets probability near zero, so the model spreads "
        "itself to cover everything, at the cost of also putting probability on in-between, less realistic outputs. "
        "A loss that only punishes unrealistic samples pushes the other way, towards dropping rare kinds.",
        diagram="""
 real data   :   ###          ###      (two kinds)
 covers both :  #####........#####     some mass between
 drops one   :   ###                   one kind lost
""",
        topic="generative-idea", level=4),

    # ------------------------------------------------------------ autoencoder
    mcq("An autoencoder is a network with an encoder, which squeezes the input into a short code, and a decoder, "
        "which expands the code again. For one input x, what is the network trained to output?",
        ["A copy of the input x",
         "A class label for x",
         "The example after x",
         "A vector of random noise"], 0,
        "The prefix 'auto' means self.",
        "The target is the input itself, so no labels are needed. The loss, called the reconstruction error, "
        "measures how far the output is from the input.",
        diagram="""
   x  ->  [ encoder ]  ->  code  ->  [ decoder ]  ->  x_hat
  input                   (short)                    rebuild

            loss = how far x_hat is from x
""",
        analogy="Summarise a chapter on one page, then ask a friend to rewrite the chapter from your page alone. "
                "How close the rewrite comes is the test of your summary.",
        topic="autoencoder", level=1),
    out("""
import numpy as np
x = np.array([1.0, 2.0, 3.0, 4.0])        # the input
x_hat = np.array([1.0, 2.0, 2.0, 4.0])    # the autoencoder's rebuild
print(float(((x - x_hat) ** 2).mean()))
""",
        ["0.25", "1.0", "0.5", "0.0"], 0,
        "Only one of the four positions differs. Square the difference, then average over all four.",
        "The differences are 0, 0, 1 and 0. Squared and averaged over four values: 1 / 4 = 0.25. This mean squared "
        "error is the usual reconstruction loss.",
        question="Reconstruction error as a mean squared error. What does this print?",
        topic="autoencoder", level=1),
    fill("In an autoencoder, the half that turns the short code back into something shaped like the input is "
         "called the _____.", "decoder",
         "The other half, which makes the code, is the encoder.",
         "The encoder compresses the input into the code; the decoder expands the code into a reconstruction. "
         "They are trained together, end to end, on the reconstruction error.",
         topic="autoencoder", level=1),
    out("""
import torch, torch.nn as nn
enc = nn.Linear(784, 32)
dec = nn.Linear(32, 784)
x = torch.zeros(16, 784)          # 16 flattened 28x28 images
code = enc(x)
print(tuple(code.shape), tuple(dec(code).shape))
""",
        ["(16, 32) (16, 784)", "(32,) (784,)", "(16, 784) (16, 32)", "(784, 32) (32, 784)"], 0,
        "The batch size never changes. Only the last number, the features per image, does.",
        "`nn.Linear(784, 32)` maps each of the 16 rows from 784 numbers to 32, and the decoder maps them back to "
        "784. Each image is squeezed to about 4% of its size on the way through.",
        topic="autoencoder", level=2),
    out("""
import torch.nn as nn
ae = nn.Sequential(nn.Linear(784, 32), nn.ReLU(), nn.Linear(32, 784))
print(sum(p.numel() for p in ae.parameters()))
""",
        ["50992", "50176", "25904", "51200"], 0,
        "A linear layer has inputs x outputs weights plus one bias per output. ReLU has no parameters.",
        "Encoder: 784 x 32 + 32 = 25,120. Decoder: 32 x 784 + 784 = 25,872. Total 50,992. The decoder has more "
        "biases than the encoder because it has more outputs.",
        question="How many trainable numbers does this small autoencoder have?",
        topic="autoencoder", level=2),
    mcq("An autoencoder for rows of 100 numbers is given a code of 100 units, with no other restriction, and "
        "reaches zero reconstruction error. What has it most likely learned?",
        ["To pass each input through unchanged",
         "The 100 most useful features of the data",
         "To sort the inputs into 100 clusters",
         "A compressed summary of each input"], 0,
        "Is there anything forcing this network to squeeze the input?",
        "With a code as wide as the input, copying each number straight through is a perfect solution, and it "
        "teaches the network nothing about the data. The bottleneck is what forces it to find structure.",
        analogy="An exam where you may bring the full textbook tests copying. Allow only one page of notes and you "
                "must decide what matters.",
        diagram="""
 100 -> [ 100 ] -> 100     nothing is squeezed
 100 -> [  10 ] -> 100     must choose what to keep
""",
        topic="autoencoder", level=2),
    tf("An autoencoder with a narrow code, trained only on photos of faces, will usually rebuild a photo of a "
       "car much worse than it rebuilds a new face.", True,
       "The code is small. What did the network learn to spend it on?",
       "The network learned to describe a face in a few numbers: pose, lighting, features. Those numbers cannot "
       "describe a car, so the rebuild is poor. An autoencoder is a compressor tuned to its training data.",
       topic="autoencoder", level=2),
    out("""
import numpy as np
x = np.array([0.0, 1.0, 0.0, 0.0])           # one bright pixel
shifted = np.array([0.0, 0.0, 1.0, 0.0])     # sharp, one pixel off
blurry = np.array([0.0, 0.5, 0.5, 0.0])      # smeared over both
mse = lambda a: float(((x - a) ** 2).mean())
print(mse(shifted), mse(blurry))
""",
        ["0.5 0.125", "0.25 0.5", "0.5 0.25", "0.125 0.5"], 0,
        "The shifted rebuild is wrong by 1 in two positions; the blurry one is wrong by 0.5 in two positions.",
        "Shifted: (0 + 1 + 1 + 0) / 4 = 0.5. Blurry: (0 + 0.25 + 0.25 + 0) / 4 = 0.125. Squared error prefers the "
        "smeared answer to a sharp one that is slightly misplaced. That is one reason reconstructions trained "
        "with pixel-wise squared error look soft.",
        question="Two rebuilds of a 4-pixel image are scored by mean squared error. What does this print?",
        topic="autoencoder", level=3),
    mcq("An autoencoder with a very deep encoder and decoder and a code of a single number reaches almost zero "
        "error on its 1,000 training images, yet rebuilds new images badly. What most likely happened?",
        ["The code became an index into the training images",
         "The single number captured the main feature of the images",
         "The decoder ignored the code and output the average image",
         "The bottleneck was too narrow for gradients to pass"], 0,
        "A real number can take 1,000 different values. What could a powerful decoder do with each one?",
        "A narrow code limits capacity only if the encoder and decoder are limited too. Powerful enough networks "
        "can assign each training image its own code value and memorise the lookup, which says nothing about new "
        "images. Outputting the average image would not give near-zero error.",
        topic="autoencoder", level=4),

    # ------------------------------------------------------------ ae-variants
    fill("An autoencoder that is fed a photo with random speckles added, and is trained to output the clean "
         "original photo, is called a _____ autoencoder.", "denoising",
        "Speckles are a kind of noise. The name says what the model does to it.",
        "The input is the corrupted version and the target is the clean one. To do well the network must know "
        "what real photos look like, which is the useful thing it learns.",
        diagram="""
 clean x --add noise--> noisy x --> [ AE ] --> x_hat
    |                                            |
    +----------- loss compares these ------------+
""",
        topic="ae-variants", level=1),
    tf("When an autoencoder is used for anomaly detection, an input that it rebuilds badly is treated as more "
       "suspicious than one it rebuilds well.", True,
       "What kind of input did the autoencoder practise rebuilding?",
       "The autoencoder learned to rebuild the normal data it was trained on. A large reconstruction error says "
       "the input does not follow those patterns, so the error is used as the anomaly score.",
       topic="ae-variants", level=1),
    out("""
readings = [20.1, 19.8, 35.0, 20.3]    # four new sensor readings
rebuilt = [20.0, 20.0, 21.0, 20.2]     # the autoencoder's rebuilds
errors = [abs(a - b) for a, b in zip(readings, rebuilt)]
print([i for i, e in enumerate(errors) if e > 2.0])
""",
        ["[2]", "[0, 1, 3]", "[14.0]", "[35.0]"], 0,
        "Which reading did the autoencoder fail to reproduce? Positions are counted from 0.",
        "The autoencoder pulls every rebuild towards what normal readings look like, about 20. Three readings come "
        "back almost unchanged. The reading 35.0 comes back as 21.0, an error of 14, so position 2 is flagged. "
        "The gap between an input and its rebuild is the anomaly score.",
        question="An autoencoder trained on normal sensor readings rebuilds four new readings. A reading is "
                 "flagged when its rebuild is off by more than 2.0. Which positions does this print?",
        topic="ae-variants", level=1),
    mcq("A factory wants an autoencoder to raise an alarm when a motor sounds faulty. Faults are rare and each "
        "one sounds different. Which recordings should the autoencoder be trained on?",
        ["Recordings of normal running only",
         "Recordings of known faults only",
         "An equal mix of normal and faulty",
         "Recordings of silence as a baseline"], 0,
        "The alarm is 'this is rebuilt badly'. What must the model be good at rebuilding?",
        "Trained on normal sound only, the model rebuilds normal well and anything else badly, including faults "
        "nobody has heard before. Training on faults would teach it to rebuild them, which removes the alarm.",
        analogy="A cashier who has handled thousands of genuine notes notices a fake because it feels unlike "
                "them, without having studied every kind of forgery.",
        diagram="""
 familiar sound -> [AE] -> close rebuild -> small error
 strange sound  -> [AE] -> poor rebuild  -> LARGE error
                                            -> alarm
""",
        topic="ae-variants", level=2),
    out("""
import numpy as np
code = np.array([0.0, 0.5, 0.0, -1.5])
rebuild_error = 0.3
penalty = 0.1 * float(np.abs(code).sum())
print(round(rebuild_error + penalty, 2))
""",
        ["0.5", "0.3", "2.3", "0.55"], 0,
        "Add up the sizes of the code values, ignoring signs, then multiply by 0.1.",
        "The absolute values sum to 0.5 + 1.5 = 2.0, so the penalty is 0.2 and the total loss is 0.5. Every active "
        "code unit costs something, so the network learns to switch on only the few it needs for each input.",
        question="A sparse autoencoder adds a penalty on the size of the code values to the reconstruction error. "
                 "What total loss does this print?",
        topic="ae-variants", level=2),
    mcq("A denoising autoencoder has a code as wide as its input. Why can it still not get a low loss by "
        "copying its input to its output?",
        ["A copy would still contain the noise",
         "A wide code cannot hold a full copy",
         "The noise blocks the gradient signal",
         "Copying is forbidden by the optimiser"], 0,
        "Compare what goes in with what the loss compares the output to.",
        "The loss compares the output with the clean original, but the input is the noisy version. A copy of the "
        "input keeps the noise and so keeps a high loss. Corruption does the job that a narrow code does elsewhere.",
        analogy="A proofreading exercise: you are handed text with typos and marked against the clean text, so "
                "retyping exactly what you see earns nothing.",
        topic="ae-variants", level=2),
    fill("An autoencoder whose loss includes a penalty that keeps most code units at or near zero for any one "
         "input is called a _____ autoencoder.", "sparse",
         "The same word describes a matrix that is mostly zeros.",
         "A sparse autoencoder may have many code units, but only a few fire for each input. The limit is on "
         "activity, not on width, so each unit tends to stand for one specific pattern.",
         topic="ae-variants", level=2),
    mcq("An autoencoder is trained on normal card transactions, and the alert threshold on reconstruction "
        "error has to be set. Which is the soundest way?",
        ["A high percentile of errors on held-out normal data",
         "The single lowest error seen anywhere in the training data",
         "A fixed value of 0.5, as for a predicted probability",
         "The average error over all of the training data"], 0,
        "The threshold decides how many normal transactions raise a false alarm.",
        "Errors on held-out normal data show how large an error normal behaviour produces. Taking, say, the 99th "
        "percentile fixes the false-alarm rate at about 1%. Training errors are too optimistic, the mean would "
        "flag a large share of normal data, and an error is not a probability.",
        diagram="""
 count of held-out normal transactions
  |#
  |####
  |########
  |#############             | <- threshold?
  +--------------------------+-------> rebuild error
""",
        topic="ae-variants", level=3),
    mcq("The 'normal' training data for an anomaly-detecting autoencoder silently contains about 5% fraud. "
        "What is the likely effect?",
        ["It learns to rebuild fraud too, so fraud scores lower",
         "It flags all fraud, having seen what fraud looks like",
         "Training fails, as the two kinds of data conflict",
         "Nothing changes, as 5% is too little to be learned"], 0,
        "The loss rewards rebuilding everything in the training set.",
        "The autoencoder is rewarded for rebuilding whatever it is shown. With enough fraud in the training set it "
        "learns those patterns as well, their error drops, and they slip under the threshold. Clean the training "
        "data or use a method that is robust to contamination.",
        topic="ae-variants", level=3),
    mcq("An autoencoder is trained only on images of the handwritten digit 8, and it rebuilds new 8s well. At "
        "test time, images of the digit 1, which it has never seen, get an even lower reconstruction error than "
        "new 8s, so they are not flagged. What explains this?",
        ["A simple input is easy to rebuild, even if unseen",
         "The model memorised its training 8s and fails on new ones",
         "The error always falls as an input gets more unusual",
         "The model treats a 1 as noise and so leaves it out"], 0,
        "How many pixels of a thin vertical stroke are there to get wrong?",
        "Reconstruction error measures how hard an input is to rebuild, not only how unusual it is. A thin stroke "
        "has few bright pixels and can be assembled from pieces the network already knows, so its error is low. "
        "No threshold helps when the anomaly scores below normal data. Test the score on known anomalies, and "
        "compare it with a baseline such as how complex each input is.",
        topic="ae-variants", level=4),

    # ------------------------------------------------------------ latent-space
    fill("The code an autoencoder gives an input is a point in a space of all possible codes. Because the code "
         "is hidden inside the network and not part of the data, this is called the _____ space.", "latent",
         "It is a word meaning hidden or not directly observed.",
         "Latent means hidden. Each input maps to one point in the latent space, and inputs that are alike "
         "usually land near each other.",
         topic="latent-space", level=1),
    out("""
import numpy as np
z_a = np.array([0.0, 2.0])     # code of image A
z_b = np.array([4.0, 6.0])     # code of image B
print(((z_a + z_b) / 2).tolist())
""",
        ["[2.0, 4.0]", "[4.0, 8.0]", "[2.0, 2.0]", "[1.0, 5.0]"], 0,
        "Average the first numbers together, then the second numbers.",
        "(0 + 4) / 2 = 2 and (2 + 6) / 2 = 4. Decoding this halfway code gives an output between the two images. "
        "Walking along the line between two codes is called interpolation.",
        question="The codes of two images are averaged to get a point halfway between them. What does this print?",
        topic="latent-space", level=1),
    mcq("You want to morph one face into another with a trained autoencoder. Which values do you blend, step "
        "by step?",
        ["The two codes, decoding each blend",
         "The two images, one pixel at a time",
         "The weights of the two decoders",
         "The two reconstruction errors"], 0,
        "Where does the network keep its compact description of each face?",
        "Encode both faces, take points on the line between the two codes, and decode each one. The blending "
        "happens in the latent space, where a small move changes the meaning of the output a little.",
        diagram="""
 face A -> enc -> zA *----*----*----* zB <- enc <- face B
                     |    |    |    |
                    dec  dec  dec  dec
                     A   ...  ...   B
""",
        topic="latent-space", level=1),
    fill("Two codes are a = (0, 8) and b = (4, 0). The point a quarter of the way from a to b is "
         "0.75 * a + 0.25 * b = (1, _____).", "6",
         "Work on the second numbers only: 0.75 times 8, plus 0.25 times 0.",
         "0.75 x 8 + 0.25 x 0 = 6, and the first number is 0.75 x 0 + 0.25 x 4 = 1. Stepping the weight from 0 to "
         "1 walks the code from a to b in a straight line.",
         topic="latent-space", level=2),
    mcq("A plain autoencoder is trained on handwritten digits. You pick a code at random, decode it, and get a "
        "meaningless smudge. Why?",
        ["The decoder was never trained on codes in that region",
         "The decoder needs the encoder to run at the same time",
         "The code was too short to hold a whole digit image",
         "The decoder can only output its training images"], 0,
        "Which codes did the decoder ever receive during training?",
        "The decoder only ever saw the codes of real digits. Nothing in the loss says what to output for a code "
        "between or far from them, so those regions are holes.",
        diagram="""
   latent space of a plain autoencoder

     (3s)            (7s)
      **               **
      **      ?        **        ? = hole: never
                                     seen in training
             (0s)
              **
""",
        analogy="A city map where only a few neighbourhoods were surveyed: ask it about the blank areas in "
                "between and whatever it shows is made up.",
        topic="latent-space", level=2),
    tf("Averaging the pixels of two face photos gives the same picture as decoding the average of their two "
       "codes.", False,
       "Picture two slides laid on top of each other on a projector.",
       "Averaging pixels gives a ghostly overlay with two noses. Averaging codes and decoding can give one face "
       "with in-between features, because the code describes what is in the picture, not where the ink is.",
       topic="latent-space", level=2),
    out("""
import numpy as np
smiling = np.array([3.0, 1.0])     # mean code of smiling faces
neutral = np.array([1.0, 1.0])     # mean code of neutral faces
face = np.array([0.0, 5.0])        # code of a new neutral face
print((face + (smiling - neutral)).tolist())
""",
        ["[2.0, 5.0]", "[3.0, 1.0]", "[4.0, 7.0]", "[-2.0, 5.0]"], 0,
        "First find what changes between neutral and smiling. Then apply that change to the new face.",
        "smiling - neutral = (2, 0): a direction in latent space that stands for 'add a smile'. Adding it to the "
        "new code gives (2, 5). In a well-organised latent space, decoding that tends to show the same person "
        "smiling. It is a tendency, not a guarantee.",
        question="In a well-organised latent space, a feature can correspond to a direction. What code does this "
                 "print for the edited face?",
        topic="latent-space", level=3),
    mcq("A plain autoencoder has a good decoder, yet it is a poor generator of new samples. What is missing?",
        ["A known distribution to draw codes from",
         "A much larger code with many more dimensions",
         "A second decoder trained on noise",
         "A label for every training input"], 0,
        "Generating means choosing a code without having an input to encode.",
        "To generate, you must pick codes that the decoder can handle. A plain autoencoder never says where its "
        "valid codes lie or how they are spread. A VAE fixes that by training the codes to follow a standard "
        "normal distribution, which you can sample.",
        topic="latent-space", level=3),
    out("""
import numpy as np
a = np.array([3.0, 0.0])
b = np.array([0.0, 3.0])
mid = (a + b) / 2
length = lambda v: round(float(np.linalg.norm(v)), 2)
print(length(a), length(b), length(mid))
""",
        ["3.0 3.0 2.12", "3.0 3.0 3.0", "3.0 3.0 1.5", "3.0 3.0 4.24"], 0,
        "The midpoint is (1.5, 1.5). Its length is the square root of 1.5 squared plus 1.5 squared.",
        "The midpoint has length sqrt(2.25 + 2.25) = 2.12, shorter than either end. In a high-dimensional Gaussian "
        "latent space almost all samples lie at about the same distance from the origin, so a straight-line "
        "midpoint falls closer in, where the decoder saw few codes. Interpolating along the arc (spherical "
        "interpolation) keeps the length.",
        question="Two codes of equal length point in different directions. The code prints the lengths of both "
                 "and of their straight-line midpoint. What does it print?",
        diagram="""
   b
   | \\
   |   m        m = straight-line midpoint
   |     \\
   0 ------ a
""",
        topic="latent-space", level=4),

    # ------------------------------------------------------------ vae
    mcq("A plain autoencoder's encoder gives one fixed code per input. What does the encoder of a variational "
        "autoencoder (VAE) give for one input?",
        ["A mean and a spread for each code dimension",
         "One fixed code vector, exactly as before",
         "A probability that the input is a real example",
         "A class label and its confidence score"], 0,
        "The encoder no longer commits to a single point.",
        "The VAE encoder describes a small bell curve for each code dimension: its centre (mean) and its width "
        "(spread). The actual code is drawn from that curve, so the same input gives slightly different codes.",
        diagram="""
            +--> mu -----+
 x -> [enc]-+            +--> z -> [dec] -> x_hat
            +--> sigma --+
                     z = mu + sigma * eps,  eps ~ N(0, 1)
""",
        analogy="A pin on a map becomes a pin with a circle of uncertainty drawn around it.",
        topic="vae", level=1),
    tf("After training, a VAE can make new samples with its decoder alone, by feeding it codes drawn from a "
       "standard normal distribution.", True,
       "Training pushed the codes of real inputs towards one particular, simple distribution.",
       "Training keeps the code distributions close to a standard normal (mean 0, spread 1), so codes drawn from "
       "that distribution land where the decoder has been trained. The encoder is not needed to generate.",
       topic="vae", level=1),
    out("""
import numpy as np
mu = np.array([1.0, -2.0])       # means from the encoder
sigma = np.array([0.5, 2.0])     # spreads from the encoder
eps = np.array([2.0, -1.0])      # fixed here; random in practice
print((mu + sigma * eps).tolist())
""",
        ["[2.0, -4.0]", "[3.5, -1.0]", "[1.0, -2.0]", "[2.0, 0.0]"], 0,
        "Do each dimension on its own: multiply the spread by eps, then add the mean.",
        "First dimension: 1 + 0.5 x 2 = 2. Second: -2 + 2 x (-1) = -4. The code is the mean, moved by the spread "
        "times a random number. A larger spread lets the code wander further from its mean.",
        question="A VAE draws its code as z = mu + sigma * eps. What does this print?",
        topic="vae", level=1),
    out("""
import math
def kl(mu, sigma):       # distance of N(mu, sigma) from N(0, 1)
    return 0.5 * (mu**2 + sigma**2 - 1 - math.log(sigma**2))
print([kl(0, 1), kl(1, 1), kl(2, 1)])
""",
        ["[0.0, 0.5, 2.0]", "[0.0, 1.0, 2.0]", "[1.0, 1.5, 3.0]", "[0.0, 0.5, 1.0]"], 0,
        "With sigma = 1, the log term is log(1) = 0 and sigma squared minus 1 is 0. What is left?",
        "With sigma = 1 the formula reduces to mu squared / 2: 0, 0.5 and 2. The KL term is zero when the code "
        "distribution already is the standard normal, and it grows with the square of how far the mean moves.",
        question="The VAE's KL term measures how far the encoder's bell curve is from the standard normal "
                 "N(0, 1). What does this print as the mean moves away from 0?",
        topic="vae", level=2),
    mcq("The VAE loss has two terms. In plain words, what do they ask for?",
        ["Rebuild the input well; keep the codes near N(0, 1)",
         "Rebuild the input well; fool a second, rival network",
         "Predict the right label; keep the weights small",
         "Remove the added noise; keep the codes far apart"], 0,
        "One term comes from the autoencoder, the other from wanting to sample codes later.",
        "The reconstruction term rewards a decoder output close to the input. The KL term keeps each input's code "
        "distribution close to the standard normal, so the latent space stays packed and can be sampled. "
        "The negative of this loss is called the ELBO, the evidence lower bound.",
        topic="vae", level=2),
    mcq("A VAE is trained with its KL term switched off, leaving only the reconstruction term. What does the "
        "encoder tend to do?",
        ["Make every spread tiny, giving almost one fixed code per input",
         "Widen each spread, so that the codes overlap more",
         "Push every mean to zero, so that all of the codes coincide",
         "Stop learning, as the loss has no gradient left"], 0,
        "Random movement of the code makes the decoder's job harder. What would the encoder do about it if nothing stopped it?",
        "Noise in the code only hurts reconstruction, so the encoder makes the spread tiny and places the means "
        "wherever is convenient. The model becomes a plain autoencoder again, with holes between the codes.",
        diagram="""
 with the KL term :  (..)(..)(..)(..)   blobs that touch
 without it       :   ?    ?    ?    ?
""",
        topic="vae", level=2),
    mcq("Why is the reparameterisation trick needed to train a VAE's encoder?",
        ["Backpropagation cannot pass through a random draw of the code",
         "A random draw of the code makes the decoder's output vary",
         "The KL term cannot be computed for a sampled code vector",
         "The encoder would otherwise output a negative spread"], 0,
        "Backpropagation needs every step between the loss and a weight to be a differentiable formula.",
        "'Draw z from N(mu, sigma)' is not a formula that can be differentiated, so backpropagation could not "
        "carry the reconstruction loss back to `mu` and `sigma`. Writing z = mu + sigma * eps moves the randomness "
        "into `eps` and makes z differentiable in both, with derivatives 1 and eps. The code is just as random "
        "as before; only the route for the gradient has changed.",
        topic="vae", level=3),
    out("""
import numpy as np
logvar = np.array([0.0, np.log(4.0)])    # what the encoder outputs
sigma = np.exp(0.5 * logvar)
print(sigma.round(2).tolist())
""",
        ["[1.0, 2.0]", "[0.0, 2.0]", "[1.0, 4.0]", "[0.0, 0.69]"], 0,
        "exp(0.5 * log(v)) is the square root of v.",
        "The variance is exp(logvar): 1 and 4. The spread is its square root: 1 and 2. Encoders output the log of "
        "the variance because a network can output any real number, and exp() of any real number is positive, so "
        "the spread can never come out negative.",
        question="VAE encoders usually output the log of the variance, not the spread itself. What spreads does "
                 "this print?",
        topic="vae", level=3),
    mcq("A VAE trained with a pixel-wise squared-error reconstruction term gives samples that look blurry. "
        "What is the main reason?",
        ["Its best guess for uncertain pixels is an average of the options",
         "Its decoder is always given fewer layers than its encoder",
         "Its KL term adds random noise to every pixel of the output",
         "Its codes are drawn from a distribution with far too small a spread"], 0,
        "One code is consistent with several slightly different sharp images. Which single output has the lowest squared error against all of them?",
        "The code does not pin down every detail, such as exactly where a hair falls. Squared error is smallest for "
        "the average of all the plausible sharp images, and an average of sharp images is a blurry one.",
        analogy="Asked to guess where a cricket ball will land, and scored on squared distance, the safe guess "
                "is the middle of the field: never badly wrong, and almost never exactly right.",
        topic="vae", level=3),
    mcq("While training a VAE, the KL term drops to almost zero within a few epochs. Every reconstruction then "
        "looks like the same average image, whatever the input. What has happened?",
        ["The codes carry nothing about the input to the decoder",
         "The codes spread too widely, so the decoder sees new regions",
         "The decoder is too weak to use the information in the codes",
         "The learning rate is too high, so the loss has diverged"], 0,
        "KL of zero means every input's code distribution equals N(0, 1). How much can such a code say about its input?",
        "This is posterior collapse: the encoder outputs the standard normal for every input, which makes the KL "
        "term zero but leaves the code empty. The decoder can then only output an average. Common remedies are to "
        "start with a small weight on the KL term and raise it slowly, or to lower that weight.",
        topic="vae", level=4),
    mcq("The weight on a VAE's KL term is raised well above 1. Which trade-off should you expect?",
        ["A more regular latent space, but poorer reconstructions",
         "Sharper reconstructions, but a latent space with more holes",
         "Faster sampling from the decoder, but less stable training",
         "No change, as the two terms are optimised separately"], 0,
        "The two terms pull against each other. Which one have you just made more important?",
        "A heavier KL term pulls every code distribution harder towards N(0, 1). The latent space becomes smoother "
        "and easier to sample, but each code carries less about its input, so rebuilds lose detail. Lowering the "
        "weight does the opposite.",
        topic="vae", level=4),

    # ------------------------------------------------------------ gan
    mcq("A generative adversarial network (GAN) trains two networks. One, the generator, makes fake samples. "
        "What is the job of the other, the discriminator?",
        ["To judge whether a sample is real or generated",
         "To compress each sample into a short code vector",
         "To remove the noise from a generated sample",
         "To label each sample with its correct class"], 0,
        "To discriminate means to tell two things apart.",
        "The discriminator is a classifier with two answers: real (from the training set) or fake (from the "
        "generator). Its verdicts are the signal that trains the generator.",
        analogy="A forger and a bank's note-checker: every note the checker rejects teaches the forger what to fix, "
                "and better forgeries force the checker to look harder.",
        diagram="""
 noise -> [ generator ] -> fake --+
                                  +--> [ discriminator ]
           training set -> real --+          |
                                       real or fake?
""",
        topic="gan", level=1),
    fill("In a GAN, the network that turns a vector of random noise into a fake sample is called the _____.",
         "generator",
         "The other network, which judges the samples, is the discriminator.",
         "The generator maps noise to a sample. The discriminator judges samples. After training, only the "
         "generator is needed to make new samples.",
         topic="gan", level=1),
    tf("A GAN's generator is never shown a real training image directly. What it learns about real images "
       "reaches it through the discriminator's feedback.", True,
       "Follow the arrows: which network takes the real images as input?",
       "Real images go only into the discriminator. The generator's gradient comes from how the discriminator "
       "scored its fakes, so everything it knows about real data arrives second-hand.",
       topic="gan", level=1),
    out("""
import math
d_real = 0.9      # discriminator's output on a real image
d_fake = 0.2      # discriminator's output on a generated image
loss = -math.log(d_real) - math.log(1 - d_fake)
print(round(loss, 2))
""",
        ["0.33", "1.71", "0.22", "2.41"], 0,
        "-log(0.9) is about 0.105 and -log(0.8) is about 0.223.",
        "The discriminator wants a high output on real images and a low one on fakes. Its loss is "
        "-log(0.9) - log(1 - 0.2) = 0.105 + 0.223 = 0.33. Both outputs are on the correct side, so the loss is small.",
        question="The discriminator outputs the probability that an image is real. Its loss adds -log(D) for a real "
                 "image and -log(1 - D) for a fake one. What does this print (natural log)?",
        topic="gan", level=2),
    mcq("What does the generator's loss in a GAN reward?",
        ["Fakes that the discriminator scores as real",
         "Fakes that match one training image exactly",
         "Fakes that the discriminator scores as fake",
         "Fakes that differ as much as possible"], 0,
        "The generator has no reconstruction target. Who marks its work?",
        "The generator's loss is low when the discriminator's output on its fakes is high. Nothing compares a fake "
        "with any particular real image, and nothing in the basic loss rewards variety.",
        topic="gan", level=2),
    tf("To make new images from a trained GAN, both the generator and the discriminator have to be run.", False,
       "Which network's output is the image?",
       "The discriminator is a training aid. Once training is over, an image is made by one pass of noise through "
       "the generator, and the discriminator is usually set aside.",
       topic="gan", level=2),
    out("""
import math
d_real = 0.5
d_fake = 0.5
loss = -math.log(d_real) - math.log(1 - d_fake)
print(round(loss, 2))
""",
        ["1.39", "0.0", "0.69", "1.0"], 0,
        "-log(0.5) is about 0.693, and it appears twice.",
        "When the fakes cannot be told from real data, the best the discriminator can do is answer 0.5 for "
        "everything. Its loss is then 2 x 0.693 = 1.39. This is what a guessing discriminator looks like, and it is "
        "where the game is meant to end.",
        question="Suppose the generator has become so good that the discriminator outputs 0.5 for every image, "
                 "real or fake. What is the discriminator's loss (natural log)?",
        topic="gan", level=3),
    mcq("In a generator step, a batch of generated images is passed through the discriminator and a "
        "cross-entropy loss is computed. Which target label do the generated images get in this step?",
        ["Real, since the generator wants them scored as real",
         "Fake, since the images came from the generator",
         "Half real and half fake, to keep the game in balance",
         "No label, since the generator step is unsupervised"], 0,
        "A loss is low when the output matches the target. What output does the generator want?",
        "The generator is trying to make the discriminator say 'real', so in its step the fakes are given the "
        "label real and the resulting gradient is applied to the generator only. In the discriminator's step the "
        "same fakes are labelled fake.",
        topic="gan", level=3),
    out("""
d = 0.01          # discriminator's output on a fake, early on
slope_a = 1 / (1 - d)     # size of slope of log(1 - d)
slope_b = 1 / d           # size of slope of -log(d)
print(round(slope_a, 2), round(slope_b, 2))
""",
        ["1.01 100.0", "100.0 1.01", "0.99 0.01", "1.0 1.0"], 0,
        "1 / 0.99 is just over 1. What is 1 / 0.01?",
        "With d = 0.01 the loss log(1 - d) has a slope of about 1, while -log(d) has a slope of 100. Early fakes "
        "are easy to reject, so d is near 0 and the first form gives the generator a weak signal exactly when it "
        "needs a strong one. That is why generators are usually trained to minimise -log(d), the 'non-saturating' "
        "loss.",
        question="Early in training the discriminator easily rejects fakes. A generator can be trained to minimise "
                 "log(1 - d) or to minimise -log(d), where d is the discriminator's output on a fake. The code "
                 "prints the size of each loss's slope with respect to d. What does it print?",
        topic="gan", level=4),

    # ------------------------------------------------------------ gan-failures
    fill("A GAN is trained on handwritten digits 0 to 9. Its samples are sharp, but every one is a 1 or a 7. "
         "A 'mode' is one peak of a distribution, here one kind of digit, so this failure is called "
         "mode _____.", "collapse",
        "The variety has caved in to a couple of kinds.",
        "Mode collapse means the generator covers only a few of the kinds (modes) of data. Each sample can look "
        "perfect; what is missing is the variety of the training set.",
        diagram="""
 real data :  0 1 2 3 4 5 6 7 8 9
 generated :  1 7 1 1 7 7 1 7 1 7     <- sharp, but 2 kinds
""",
        topic="gan-failures", level=1),
    tf("If the generator's loss keeps falling during GAN training, the generated images must be getting "
       "better.", False,
       "The generator's loss is measured against an opponent that is itself changing.",
       "The generator's loss only says how well it fools the current discriminator. It also falls when the "
       "discriminator gets worse or when the generator collapses to a few outputs that happen to fool it. "
       "Look at the samples.",
       topic="gan-failures", level=1),
    out("""
generated = [1, 7, 1, 1, 7, 7, 1, 7]     # digit shown in each sample
kinds = len(set(generated))
print(kinds, "of 10")
""",
        ["2 of 10", "8 of 10", "1 of 10", "7 of 10"], 0,
        "A set keeps each distinct value once.",
        "The eight samples contain only the digits 1 and 7, so the set has 2 members. Counting how many kinds of "
        "output appear, here with the help of a digit classifier, is a simple check for mode collapse.",
        question="A digit classifier names the digit in each of eight generated samples. How many of the ten "
                 "digit kinds did the generator produce?",
        topic="gan-failures", level=1),
    mcq("Early in GAN training the discriminator reaches almost 100% accuracy, and from then on the generator "
        "stops improving. Why?",
        ["Its certain verdicts give the generator little gradient",
         "Its high accuracy means the generator has already converged",
         "Its weights are frozen once the accuracy passes a threshold",
         "Its verdicts become random, so the generator is confused"], 0,
        "A sigmoid output pinned near 0 is on the flat part of its curve.",
        "A discriminator that is certain about every fake has outputs pinned near 0, where its response to small "
        "changes in the fake is almost flat. The generator gets nearly zero gradient and no hint of which way to "
        "move. The generator learns best from a discriminator that is good, not perfect.",
        analogy="A teacher who writes only 'wrong' on every answer gives the student nothing to improve with. "
                "Marks that say how wrong, and where, are what teach.",
        diagram="""
 D's output
  1 |              _______
    |            /
    |          /
  0 |________/
      clearly fake  ...  clearly real
""",
        topic="gan-failures", level=2),
    mcq("A GAN has no likelihood on held-out data to plot, so there is no validation loss curve. Which habit "
        "best replaces it for tracking progress?",
        ["Viewing samples from the same fixed noise at regular intervals",
         "Stopping when the generator's loss reaches its lowest value",
         "Stopping when the discriminator's accuracy reaches 100%",
         "Viewing the generator's weight histograms at regular intervals"], 0,
        "If the noise changed every time, could you tell an improvement from a lucky draw?",
        "Generating from the same noise vectors every few hundred steps shows how the same samples change: sharpening, "
        "collapsing to copies of each other or flipping between styles. Neither loss is a reliable progress bar, "
        "and a perfect discriminator is a warning sign.",
        topic="gan-failures", level=2),
    tf("A generator can fool its discriminator almost completely while producing only a small part of the "
       "variety found in the real data.", True,
       "The discriminator judges one sample at a time.",
       "Each fake is judged alone as real-looking or not. A generator that makes a few kinds of sample very "
       "well passes that test, which is why mode collapse can go unnoticed in the losses.",
       topic="gan-failures", level=2),
    mcq("Why does the basic GAN loss leave room for mode collapse?",
        ["It scores each fake alone, so nothing rewards variety",
         "It compares each fake with every single training image",
         "It penalises fakes that differ from one another",
         "It trains the generator on too little random noise"], 0,
        "Think about what the discriminator is shown at one time.",
        "The discriminator sees samples one by one and asks only 'does this look real?'. A batch of a hundred "
        "identical convincing fakes scores as well as a hundred varied ones. Remedies let the discriminator see "
        "statistics of a whole batch, or change the loss.",
        analogy="A student who finds that one memorised essay satisfies the examiner writes that same essay for "
                "every question.",
        topic="gan-failures", level=3),
    mcq("Ordinary training minimises one loss and usually settles. Why can GAN training keep circling without "
        "settling, even with a small learning rate?",
        ["Each network's target moves whenever the other one updates",
         "Each network's loss surface has too many local minima",
         "The two networks are forced to share one learning rate",
         "The random noise input changes in every training batch"], 0,
        "What is each player's loss measured against?",
        "The generator's loss depends on the current discriminator and the other way round. There is no single "
        "quantity both are lowering, so a step that helps one can undo the other's progress, and the pair can "
        "chase each other in circles.",
        diagram="""
  G makes kind A  ---->  D learns to reject A
        ^                        |
        |                        v
  D forgets B     <----  G switches to kind B
""",
        topic="gan-failures", level=3),
    out("""
x, y = 1.0, 1.0          # balanced point of the game is (0, 0)
lr = 0.5
for _ in range(2):       # x lowers x*y, y raises x*y, together
    x, y = x - lr * y, y + lr * x
print(x, y)
""",
        ["-0.25 1.75", "0.25 0.25", "0.0 0.0", "0.5 1.5"], 0,
        "Both updates use the old values. After one round: x = 1 - 0.5 = 0.5 and y = 1 + 0.5 = 1.5.",
        "Round 1 gives (0.5, 1.5). Round 2 gives x = 0.5 - 0.75 = -0.25 and y = 1.5 + 0.25 = 1.75. The point is "
        "now further from (0, 0) than where it started: the players spiral outwards. Plain simultaneous gradient "
        "steps need not converge in a two-player game, which is the root of GAN instability.",
        question="A toy two-player game: x wants the product x * y small, y wants it large. The slope of x * y "
                 "with respect to x is y, and with respect to y is x. Both take a gradient step at the same time. "
                 "What does this print?",
        topic="gan-failures", level=4),
    mcq("A GAN's discriminator loss sits near zero, the generator's loss keeps climbing, and the samples stay "
        "noise. Which of these changes goes at the cause?",
        ["Weaken the discriminator, e.g. a lower learning rate for it",
         "Strengthen the discriminator, e.g. more of its steps per round",
         "Lengthen the training run without changing anything else",
         "Shrink the generator, e.g. remove some of its layers"], 0,
        "Which network is winning, and what does the losing one need from it?",
        "The discriminator is winning so easily that the generator gets no useful gradient. Handicapping the "
        "discriminator (lower learning rate, fewer updates, softened real labels, added input noise) restores the "
        "signal. Another route is a loss that still gives a gradient when the discriminator is far ahead. Making "
        "the discriminator stronger, shrinking the generator or just waiting leaves the generator stuck.",
        topic="gan-failures", level=4),

    # ------------------------------------------------------------ diffusion
    mcq("A diffusion model has a 'forward process' that is applied to each training image. What does it do?",
        ["Adds a little random noise at each of many steps",
         "Removes a little random noise at each of many steps",
         "Squeezes the image into a short code in one step",
         "Sorts the image into real or fake in one step"], 0,
        "Think of ink diffusing in water: order slowly turns into a uniform blur.",
        "The forward process slowly destroys the image by adding a small amount of Gaussian noise again and "
        "again, until nothing but noise is left. The model's task is to learn the way back.",
        analogy="A drop of ink spreading in a glass of water: each moment blurs it a little more until the water "
                "is evenly grey. Diffusion models learn to run that film backwards.",
        diagram="""
 forward:  image -> +noise -> +noise -> ... -> pure noise
 reverse:  image <- denoise <- denoise <- ... <- pure noise
                      (the learned part)
""",
        topic="diffusion", level=1),
    tf("In a standard diffusion model, the forward (noising) process has no weights to learn.", True,
       "Does adding random noise by a fixed recipe need a neural network?",
       "Adding noise follows a fixed schedule chosen in advance. All the learning is in the reverse direction, "
       "where a network is trained to remove the noise.",
       topic="diffusion", level=1),
    mcq("In the standard set-up, what is the neural network in a diffusion model trained to do?",
        ["Given a noisy image, predict the noise in it",
         "Given a clean image, predict its class label",
         "Given a noisy image, say if it is real or fake",
         "Given a clean image, squeeze it to a code"], 0,
        "If you knew exactly what was added, you could subtract it.",
        "The network is shown a noised training image and asked for the noise that was added. Since the added "
        "noise is known during training, this is plain regression. Knowing the noise is what lets the sampler "
        "take a small step back towards a clean image.",
        topic="diffusion", level=1),
    out("""
keep = 0.9        # share of the signal's variance kept per step
print(round(keep ** 10, 2), round(keep ** 30, 2))
""",
        ["0.35 0.04", "0.9 0.9", "0.0 0.0", "9.0 27.0"], 0,
        "Keeping 0.9 each step multiplies: 0.9 x 0.9 x ... Is 0.9 to the power 10 nearer to 0.9 or to 0.35?",
        "The kept shares multiply: 0.9 ** 10 = 0.35 and 0.9 ** 30 = 0.04. Each step removes little, yet after 30 "
        "steps only about 4% of the original signal is left. Many small steps add up to near-complete destruction.",
        question="Each forward step keeps 90% of what remains of the original image's signal and replaces the rest "
                 "with noise. What share is left after 10 steps and after 30 steps?",
        diagram="""
 step  :   0       1       2      ...    10    ...    30
 signal:  100% -> 90% -> 81% ->   ...     ?    ...     ?
""",
        topic="diffusion", level=2),
    fill("A diffusion sampler runs 50 denoising steps and each step is one network call of 40 ms. Generating "
         "one image takes about _____ seconds.", "2",
         "Multiply the steps by the time per step, then convert milliseconds to seconds.",
         "50 x 40 ms = 2,000 ms = 2 seconds. A model that needs one network call per sample would take 40 ms. "
         "The many calls per sample are why diffusion models are slow to sample.",
         topic="diffusion", level=2),
    out("""
import math
x0 = 2.0          # one pixel of the clean image
keep = 0.64       # share of signal variance left at step t
eps = -1.0        # the noise draw (fixed here)
x_t = math.sqrt(keep) * x0 + math.sqrt(1 - keep) * eps
print(round(x_t, 2))
""",
        ["1.0", "0.92", "2.2", "1.6"], 0,
        "The square root of 0.64 is 0.8, and the square root of 0.36 is 0.6.",
        "x_t = 0.8 x 2.0 + 0.6 x (-1.0) = 1.6 - 0.6 = 1.0. Because adding Gaussian noise many times equals adding "
        "one bigger dose, the noisy image at any step can be computed in one jump like this. Training picks a "
        "random step for each image and never has to walk the whole chain.",
        question="The noisy version of a pixel at step t can be computed directly from the clean pixel: scale the "
                 "signal down and mix in noise. What does this print?",
        topic="diffusion", level=3),
    mcq("Why is training a diffusion model usually more stable than training a GAN?",
        ["It is plain regression on a fixed target, with no opponent",
         "It uses a much smaller network, with far fewer weights",
         "It needs only a few training images, so batches are clean",
         "It has no randomness, so every run gives the same result"], 0,
        "Compare what each one's loss is measured against.",
        "The network is asked to predict the noise that was added, a target that is known and does not move. "
        "That is a single loss going downhill. A GAN's two networks each chase a target that the other keeps "
        "changing.",
        topic="diffusion", level=3),
    tf("A diffusion model needs a separate denoising network for each of its noise steps.", False,
       "How would one network know how much noise to expect in its input?",
       "One network is shared across all steps. It receives the step number (or noise level) as an extra input, "
       "so the same weights learn to handle heavy noise early in sampling and light noise at the end.",
       topic="diffusion", level=3),
    mcq("Why does a diffusion model remove noise in many small steps, when a single network call from pure "
        "noise to image would be far faster?",
        ["Undoing a small noising step is a far simpler task to learn",
         "Many steps let the network see every training image again",
         "One network call cannot output a full-resolution image",
         "Small steps are needed only to keep the gradients stable"], 0,
        "From a slightly noisy image the less noisy one is nearly determined. From pure noise, how many images are possible?",
        "After a tiny noising step, the range of images you could have come from is narrow and simple to "
        "describe (close to a bell curve), so the network's job is easy and its small errors can be corrected by "
        "later steps. From pure noise every image is still possible, and a network trained by plain regression "
        "to make that jump in one go answers with a blurry average of them. Fewer, larger steps are possible, "
        "usually at some cost in quality or with extra training.",
        analogy="A sculptor removes a little stone at a time and can correct course after each cut. A single "
                "blow would have to be perfect.",
        topic="diffusion", level=4),

    # ------------------------------------------------------------ evaluation
    mcq("A classifier is scored by accuracy: the share of outputs that match the correct label. Why can a "
        "face generator not be scored that way?",
        ["There is no single correct output to compare with",
         "Its outputs are images, and accuracy needs numbers",
         "It is trained without a loss, so nothing is measured",
         "Its outputs are random, so no score is repeatable"], 0,
        "What would the 'right answer' for a new face be?",
        "Countless different faces are all good outputs, so there is no answer key. Evaluation has to ask about "
        "the whole set of samples: do they look real, and do they cover the variety of real data?",
        analogy="Judging an essay competition: there is no answer key, so the judges ask whether each entry is "
                "good and whether the entries are all the same essay.",
        topic="evaluation", level=1),
    fill("Fidelity is how real each sample looks. A generator returns the same perfect face every time: it has "
         "high fidelity but low _____.", "diversity",
         "Picture a hundred of its samples side by side. What is missing?",
         "Diversity is whether the samples cover the variety of the real data. A good generator needs both: "
         "realistic samples and many different kinds of them.",
         diagram="""
 kinds in the real data :  A  B  C  D  E  F
 kinds in the samples   :  A  A  A  A  A  A
""",
         topic="evaluation", level=1),
    tf("FID is a score that compares a set of generated images with a set of real ones. As with accuracy, a "
       "higher FID is better.", False,
       "What does the D in FID stand for?",
       "FID (Frechet Inception Distance) is a distance between the two sets, so smaller is better and zero would "
       "mean identical statistics. It is unlike accuracy, where higher is better.",
       topic="evaluation", level=1),
    mcq("What does FID compare in order to score a set of generated images?",
        ["The mean and covariance of network features of both sets",
         "The pixels of each generated image and its nearest real one",
         "The discriminator's accuracy on the two sets of images",
         "The class labels that people assign to both sets"], 0,
        "FID never pairs up individual images. What does it work with instead?",
        "Both sets are passed through a pretrained image classifier, and the mean and covariance of its features "
        "are computed for each set. FID is the distance between those two summaries. It compares sets, never "
        "one image with another.",
        topic="evaluation", level=2),
    out("""
import numpy as np
real = np.array([1.0, 3.0])     # one feature, two real images
fake = np.array([4.0, 8.0])     # same feature, two generated
gap_mean = (real.mean() - fake.mean()) ** 2
gap_spread = (real.std() - fake.std()) ** 2
print(float(gap_mean + gap_spread))
""",
        ["17.0", "16.0", "5.0", "25.0"], 0,
        "Real: mean 2, spread 1. Generated: mean 6, spread 2.",
        "The means differ by 4 (squared: 16) and the spreads by 1 (squared: 1), so the distance is 17. A set can "
        "score badly because its average is off, because its spread is off, or both. The real FID does the same "
        "with thousands of features and a covariance matrix.",
        question="A one-feature version of the idea behind FID: compare the mean and the spread of a feature "
                 "over the real set and the generated set. What does this print?",
        topic="evaluation", level=2),
    mcq("A face generator's samples look excellent. Which check tells you whether it is simply reproducing "
        "its training photos?",
        ["Compare each sample with its nearest training images",
         "Compare the generator's loss with the discriminator's",
         "Count how many samples a classifier labels as faces",
         "Compute the average brightness of all the samples"], 0,
        "A copied photo has a twin somewhere. Where would you look for it?",
        "For each sample, find the closest training images (in pixels or, better, in a feature space) and look at "
        "them side by side. Near-identical pairs mean memorisation, which is a privacy and copyright problem that "
        "quality scores do not reveal.",
        topic="evaluation", level=2),
    mcq("Two image generators are compared by asking people which outputs look better. Which set-up gives the "
        "most trustworthy answer?",
        ["Raters see unlabelled pairs in random order",
         "Raters are told which model made each image",
         "Each team picks its ten best images to show",
         "One expert rater scores every image alone"], 0,
        "Think about what could sway a rater other than the image itself.",
        "Hiding which model made which image and shuffling the order removes expectation and position bias. "
        "Hand-picked samples hide failures, and a single rater's taste is not a measurement. Human studies are "
        "slow and costly but catch what automatic scores miss.",
        topic="evaluation", level=2),
    mcq("One paper reports an FID from 5,000 generated images and another from 50,000, using the same real "
        "data. Why should the two numbers not be compared directly?",
        ["FID shifts with the number of samples used",
         "FID is defined only for 50,000 samples",
         "FID gets noisier as more samples are added",
         "FID counts samples, so more gives a higher score"], 0,
        "The covariance of thousands of features is estimated from the samples. How good is that estimate with few of them?",
        "FID is estimated from a finite sample, and the estimate is biased: fewer samples generally give a higher "
        "(worse) number for the same model. The feature network and image preprocessing matter too. Compare only "
        "scores computed in the same way.",
        topic="evaluation", level=3),
    out("""
real = [0, 1, 2, 3]            # one feature of four real images
fake = [0, 0.1, 0.2, 9]        # the same feature, four generated
near = lambda p, pts: min(abs(p - q) for q in pts) <= 0.5
fidelity = sum(near(f, real) for f in fake) / len(fake)
coverage = sum(near(r, fake) for r in real) / len(real)
print(fidelity, coverage)
""",
        ["0.75 0.25", "0.25 0.75", "0.75 0.75", "1.0 0.25"], 0,
        "First count the generated values that sit within 0.5 of some real value. Then count the real values "
        "that have a generated value within 0.5.",
        "Three of the four generated values (0, 0.1, 0.2) are close to a real one: fidelity 0.75. Only the real "
        "value 0 has a generated value nearby: coverage 0.25. The samples are mostly realistic but bunched on one "
        "kind of real data. Measuring the two separately shows which problem you have; a single score cannot.",
        question="Two separate scores: 'fidelity' is the share of generated samples that lie near some real "
                 "sample, and 'coverage' is the share of real samples that have a generated sample near them. "
                 "What does this print?",
        diagram="""
 real :  r   r   r   r
 fake :  fff                           f
         0   1   2   3   ...           9
""",
        topic="evaluation", level=3),
    mcq("Which failure can a generator have while still getting a near-perfect FID against its training set?",
        ["Returning copies of the training images",
         "Producing only two of the ten classes present",
         "Producing blurry, washed-out images",
         "Returning the same image every time"], 0,
        "FID asks whether the two sets have the same feature statistics. Which failure leaves the statistics untouched?",
        "A model that replays training images has exactly the training set's statistics, so its FID against that "
        "set is excellent. Missing classes, blur and a repeated image all change the mean or covariance and are "
        "penalised. That is why a memorisation check and a held-out reference set are used alongside FID.",
        analogy="A student who copies the answer key scores full marks on that paper. Only a fresh paper shows "
                "whether anything was learned.",
        topic="evaluation", level=4),

    # ------------------------------------------------------------ choosing
    tf("A GAN makes a sample in a single pass through its generator.", True,
       "How many networks, and how many calls, sit between the noise and the image?",
       "Noise goes in, the generator runs once and the sample comes out. A VAE's decoder also works in one pass. "
       "A diffusion model needs many passes of its network for each sample.",
       topic="choosing", level=1),
    mcq("You want to turn an existing photo into a short code, edit the code and decode it again. Which model "
        "comes with an encoder as part of its design?",
        ["A variational autoencoder",
         "A standard GAN generator",
         "A discriminator on its own",
         "A plain image classifier"], 0,
        "Which one is an autoencoder at heart?",
        "A VAE is trained as an encoder plus a decoder, so mapping a real input to its code is built in. A "
        "standard GAN has only a noise-to-image generator; finding the code of a given photo needs extra work.",
        topic="choosing", level=1),
    fill("The family that makes a sample by starting from pure noise and cleaning it a little at a time, over "
         "many network calls, is the _____ model.", "diffusion",
        "Its name comes from the way ink spreads through water.",
        "A diffusion model samples by repeated denoising. A GAN and a VAE both turn a random vector into a sample "
        "in one pass.",
        topic="choosing", level=1),
    mcq("A phone app must show a freshly generated avatar within 30 ms of a tap. Which property of a "
        "generative model matters most here?",
        ["It samples in a single forward pass",
         "It gives a likelihood for each sample",
         "It trains without any instability",
         "It has an encoder for real photos"], 0,
        "The limit is on the time to produce one sample.",
        "The budget is per sample, so the number of network calls per sample decides. A GAN generator or a VAE "
        "decoder needs one call. A standard diffusion sampler needs many, unless it has been specially shortened.",
        topic="choosing", level=2),
    fill("Of the three families VAE, GAN and diffusion, the one trained as a two-player game, and so the hardest "
         "to keep stable, is the _____.", "GAN",
         "Which one has a generator and a discriminator?",
         "A GAN pits a generator against a discriminator, and the balance between them is delicate. A VAE and a "
         "diffusion model each minimise one ordinary loss.",
         topic="choosing", level=2),
    out("""
strengths = {
    "vae": ["one pass", "stable training", "encoder"],
    "gan": ["one pass", "sharp samples"],
    "diffusion": ["stable training", "sharp samples"],
}
need = ["stable training", "sharp samples"]
print([m for m, s in strengths.items() if all(n in s for n in need)])
""",
        ["['diffusion']", "['gan', 'diffusion']", "['vae', 'diffusion']", "['vae', 'gan', 'diffusion']"], 0,
        "A family is kept only if its list holds both needs, not just one of them.",
        "The VAE lacks sharp samples and the GAN lacks stable training, so only diffusion has both. What its list "
        "lacks, one-pass sampling, is the price. Choosing a family means starting from what the project cannot "
        "do without and seeing who is left. These are typical tendencies, not guarantees.",
        question="Some typical strengths of three families are listed. The code keeps the families that have "
                 "every strength a project needs. What does it print?",
        topic="choosing", level=2),
    mcq("A team generates extra training scans. Three needs are fixed: no rare kind of scan may be left out, "
        "fine detail must be sharp, and training must not need constant rebalancing. Sampling time does not "
        "matter. Each family below is listed with its typical weak point. For which one is the weak point "
        "harmless here?",
        ["Diffusion, whose weak point is slow sampling",
         "A GAN, whose weak point is unstable training",
         "A GAN, whose weak point is dropping rare kinds",
         "A VAE, whose weak point is blurry samples"], 0,
        "Match each weak point against the three fixed needs and the one thing that does not matter.",
        "Slow sampling is the only weak point the team has said it can live with. A GAN's unstable training and "
        "its risk of dropping rare kinds (mode collapse) break two of the needs, and a VAE's blur breaks the "
        "third. Choosing a family means finding the one whose price you can afford to pay.",
        topic="choosing", level=3),
    mcq("Which statement about likelihood, the probability a model gives to a real example, is correct?",
        ["A VAE gives a lower bound on it; a plain GAN gives none",
         "A plain GAN gives it exactly; a VAE gives none at all",
         "Both a VAE and a GAN give it exactly, as a training loss",
         "Neither gives anything, as both only produce samples"], 0,
        "Recall what each model's training signal is: an objective tied to the data's probability, or a judge's verdict?",
        "A VAE's training objective, the ELBO, is a lower bound on the log-likelihood, so it can be tracked on "
        "held-out data. A GAN is trained only through the discriminator's verdicts and defines no likelihood, "
        "which is one reason its progress is hard to monitor.",
        topic="choosing", level=3),
    mcq("Some image diffusion systems run the denoising steps on the compact code of an autoencoder and decode "
        "to pixels once, at the end. What is gained, and what is the cost?",
        ["Cheaper steps; fine detail is capped by the decoder",
         "Cheaper steps; a text request can no longer steer it",
         "Sharper detail; the decoder must run at every step",
         "Fewer steps; training turns into a two-player game"], 0,
        "Compare the size of a full-resolution image with the size of its code. Then ask which part draws the final pixels.",
        "Denoising is repeated many times, so its cost per step dominates. A code holds many times fewer numbers "
        "than the pixels, which makes every step cheaper. The price is that the final pixels come from the "
        "autoencoder's decoder, so detail it cannot rebuild is lost however good the diffusion model is. The "
        "number of steps, the noise schedule and conditioning all work as before.",
        diagram="""
 pixels -> [enc] -> small code  ~~ diffusion happens here ~~
                    small code -> [dec] -> pixels
""",
        topic="choosing", level=4),
    mcq("On the same data a GAN gives sharper samples than a VAE, while the VAE covers more of the data's "
        "variety. Which difference between their training signals explains both facts?",
        ["The VAE is punished for missing real data; the GAN only for unreal samples",
         "The VAE is punished for unreal samples; the GAN only for missing real data",
         "The VAE trains on more of the data in each batch than the GAN is able to",
         "The VAE has an encoder and the GAN has none, so the GAN sees less data"], 0,
        "Ask what each loss never checks.",
        "The VAE must reconstruct every training example, so it cannot ignore any kind of data, but its averaging "
        "loss allows blur. The discriminator only asks whether each fake looks real: blur is caught at once, but "
        "leaving out whole kinds of data costs the generator nothing.",
        diagram="""
 data :  A A A   B B B   C
 VAE  :  a a a   b b b   c      every kind, soft edges
 GAN  :  A A A   B B B          sharp, rare kind C missing
""",
        topic="choosing", level=4),
]
