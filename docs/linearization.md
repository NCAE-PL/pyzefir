
# Linearization methods

## Introduction

Linearization methods are ways of incorporate a binary switch constraints without using binary variables. In PyZefir there are two places where such an option can be desired: storages and *disjunctive generation* option for generators. In the former case it is preventing simultaneous generation and load. The latter is to define groups of generators that cannot generate simultaneously. In both cases, there are non-linear constraints of the form $x_t y_t = 0$, where $x_t$ and $y_t$ represent pair of variables, that cannot be simultaneously non-zero. In PyZefir all the variables are positive.

The simpler way to deal with such a non-linear constraints is to replace them by equivalent binary constraints. It is the option *milp*. In most circumstances it is the best way, especially using Gurobi solver, which is good for MILP problem. However, in same cases binary variables can be very problematic. 

The linearization is approximation of optimization model with  non-linear constraint $x_t y_t = 0$ by another purely LP model. The linearization need not to be only the expansion in some small parameter. A more sophisticated technics based on Fourier correlations and Clifford algebras have been also implemented. From practical point of view some initial output csv is required (a solution at the beginning) and then iterative optimization procedure (repeating optimizations). Each iteration improves the result, meaning smaller value of the objective. Except some very special cases it is impossible to get the correct minimum in just two steps. 

The available methods are
- *cleaning*
- Fourier methods: *simple_linearization*, *even*, *odd*
- Clifford methods: *clifford*, *clifford2*

Below we describe in more details the methods, presenting their default configuration parameters. 


## Cleaning method
The simplest and fastest method. Use data of previous optimization to create a *driver* that guaranties, the result of LP model will respect binary constraints.

The method can be used once; repeating it will not improve the result. It is strongly recommended to use this method after iteration procedure with Fourier/Clifford methods because *cleaning* cleans the result from numerical errors.

The cleaning method has no its own configuration section. It is because its simplicity and no need defining an extra parameters. The only parameter which affect the result is *precision* parameter in [optimization] section. By default, *precision* = 1e-6. The meaning is the following: any value greater than *precision* will be interpreted as non-zero.

## Fourier methods
Methods based of a very special real discrete Fourier transform. The transform is built out of sparse orthogonal matrix $\beta$. The number of non-zero diagonal block is govern by *block_length* parameter. The greater the block length, the better the precision of a single iteration, but the more problematic optimization problem. 

Another important parameter is *correction*. It is dimensionless parameter, that controls lower and upper bounds of auxiliary variables of the transform, $c_n$ and $d_n$. Letting *correction* = 0 means no action and *cleaning* result in the end. For *correction* = 1 auxiliary variables should cover the whole range of flexibility. Greater than one values are also possible, but they have no effect except more complicated optimization with more numerical errors.

For correlation Fourier methods *correction* = 1 by default. For *simple_linearization* the correction parameter is used to define small perturbation in Taylor expansion and, for that reason, should be small.
More information in the method description below.


Fourier methods
- simple_linearizaton
- even
- odd

### Standard defaults
Section [fourier] contains several parameters. If empty, the following defaults will be used

- block_length (int | None) = [sample_size / 60] = 146 for 8760 hour sample
- correction (float) = 1.0 - the parameter controlling the bound of dual Fourier variables; 
- matrix_decimal_precision (int) = 12,
- decimal_precision (int) = 4,
- relaxation (float) = 0
- diversification (bool) = False
- dynamic_form ({0,1}) = 0

### Simple linearization
Taylor linearization in small parameter. Its size given by *correction* parameter. In what follows, a small value is expected using this method. From practical point of view, if the correction is greater than one, then it is rescaled:
$$ correction \rightarrow 0.01 \, correction $$

This allows using simple_linearization method with the standard defaults.

The method *cleaning* is absolutely necessary to be used in the end, since the the result need not satisfy the orthogonal constraints. The smaller the correction parameter, the better orthogonality but more iterations needed.

So far *simple_linearization* is the only method allowing odd samples.

### Even and odd methods
Methods based on Fourier filter of modes; the result should satisfy all binary (orthogonality) constraints; however, *cleaning* is still recommended in the end because of numerical errors.

The recommended correction parameter is 1, i.e. using the full flexibility in the single run.

The difference between *even* and *odd* is the filtration technic, consisting in some additional constraints for even and odd modes of the Fourier transform. In practice, both methods are very similar and stable.

### Additional parameters
- relaxation: use non-zero relaxation parameter to relax orthogonality constraints. Not recommended for iterative procedure, but can simplify very complicated models

- diversification - a modification of the initial Fourier transform such that it contains more terms with different values. Good for degenerated or quasi-degenerated problems, but the price is greater wide discrepancy, so not recommended in general

- dynamic form (0 or 1) - if non-zero, then the transform will be modified from iteration to iteration being changed a little bit (an additional rotation will be performed)

## Clifford methods
Based on Clifford algebra; only two gamma matrices $\gamma_0$, $\gamma_1$ to be used from the representation. The *block_length* parameter is required to be even.

There are only two methods *clifford* and *clifford2*. They are very similar. The only difference is changing the order of gamma matrices. For *clifford2* they are replaced, i.e. $\gamma_0$ becomes $\gamma_1$; $\gamma_1$ becomes $\gamma_0$. Still, it makes bigger change than *even* and *odd* Fourier methods.

In general, Clifford methods are much faster at the beginning providing better flexibility with smaller block length than Fourier methods. However, they can be more unstable and suffer more from numerical errors in late stages of iterative procedure, requiring increasing the precision. They are also more sophisticated and more options are possible.

### Standard defaults

- block_length (int | None) = [sample_size / 146] = 60 for 8760 hour sample
- correction (float) = 0.5 
- matrix_decimal_precision (int) = 12
- decimal_precision (int) = 5
- relaxation (float) = 0
- diversification (bool) = False
- dynamic_form ({0,...,5}) = 0

Additional Clifford default parameters:

- extra_correction (float) = 0.5
- extra_extended (bool) = False
- extra_reflection (bool) = True


The meaning of *correction* is the same as in case of Fourier correlation methods. The new thing is the presence of new algorithm with *extra_correction* parameter, that can be used simultaneously with the standard one (see the description below). In particular, in a competitive parametrization above both corrections are equal to one-half.


See section *algorithms* for more details.

### Alternative options

The same as above except the following change:

- matrix_decimal_precision = 6
- decimal_precision = 6
- correction = 1.0
- extra_correction = 1.0 

To get even better precision (but far much slower calculations) use *block_length* = 120 and again *matrix_decimal_precision* = 12.



### Algorithms

#### Standard version
- *extended* = False, a non-zero *correction*. Two transforms based on gamma matrices $\gamma_0$ and $\gamma_1$. A single set of auxiliary real parameters $c_n$ 
- *extended* = True, non-zero *correction*. Two sets of variables $c_n$ and $d_n$ to get better flexibility, but slower than non-extended and more numerical errors

#### Extra version
- *extended* = False, a non-zero *extra_correction*. Using $\beta$ and $\gamma_1 \gamma_0 \beta$ as transforms; a single set of auxiliary variables $e_n$
- *extended* = True, a non-zero *extra_correction*. Two sets of variables $e_n$ and $f_n$ to get better flexibility but slower than non-extended and more numerical errors
- *extra_reflection* = True - additional sign change for the transform $\gamma_1 \gamma_0 \beta$

One can use the two algorithms simultaneously. In what follows, a single optimization can involved various number of additional auxiliary variables. The more variables, the longer calculations and more numerical errors, but better flexibility. 

The *dynamic_form* have also more options for Clifford methods. There are two groups: method 1-3 are correspondingly reflection, rotation and reflection plus rotation of the gamma matrix core. Methods 4 and 5 are correspondingly rotations with reflections and exchanging the whole gamma matrices. They are stored on hard drive in the output folder. An effective change of representation from iteration to iteration in result. 

Relaxation and diversification analogous as in the Fourier case.

