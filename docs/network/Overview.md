
# Overview

## The structure

Building the model, input data are parsed into the following classes

- *ConfigParams* 
- *Network* 

The *Network* class is for basic model elements like generators or lines and the model structure, including 
all connection between base elements. 

*ConfigParams* are for additional information, like sampling, discount rates, etc.

## Base elements

The model has the network structure. The network (class Network in the code) can be viewed as collection of busses and connections between them. Each bus is a place for adding units like generators or storages, or is a component of another structures, like Local Balancing Stacks. Buses are connecter by lines or converters (discussed below).

The main requirement for the system are balancing equations. They have to be satisfied at each bus separately. By *balancing* we understand that any demand should be covered by generations modulo inflow/outflow of energy on lines.

In the model we consider *energy types*. An energy type is a label specifying the energy under consideration, like electric energy, heat or any other, type. For instance, one can consider *transport* to be the corresponding energy type: a demand should meet the production.

We also distinguish between generators/storages
and generator/storage types. The idea is that defining a unit, some features can be assign to its type rather than the unit itself. For example, a lifetime or capex/opex costs are assigned to *generator type* rather than generator. Using generator/storage types simplifies drastically the input, since many options are defined for larger groups.

## Central systems and Local Balancing Stacks

In the model, we distinguish between *central* and *local* units. Central units are external energy sources, like heat plants or power stations. Local units are related with consumers, like e.g. local PV or heat pumps. 

The consumers are represented by *aggregated consumers*. 
Consumers are characterized by the following attributes:
- *n_consumers* (or *n_buildings*) - number of consumers
- *yearly demand* - yearly demand of each energy type, e.g. electricity, heat. An aggregated consumer can have one or more energy types
- *demand profiles* - demand profiles. They are normalized time series - the sum over all hours equals one.

To define aggregates (and demand) one have to define Local Balancing Stack, LBS. LBS are local technologies covering the needs of aggregated consumers. They should match to the corresponding aggregates in the sense that each LBS should have all energy types of the corresponding aggregated consumer. 

A consumer (demand) can be connected to one or more LBS. The connection is related with fractions expressing the percentage share of LBS.  In the first year of the time horizon, the so called *base* year, all fractions are fixed. For instance, for two LBS's LBS1 and LBS2 base fractions related with an aggregate of a certain type should sum to one, so can be e.g. 0.3 and 0.7 correspondingly. Starting from year=1 (the first optimization year) fractions are optimization subject, so will be set automatically.

LBS can be very simple or more complex. In the simplest case of only one energy type, a LBS can be composed only from one bus with some generation unit, being also connected (or not) to the central system. For more energy types more buses are needed. Additionally, one can add an internal structure, inner buses and lines, etc. A convenient way of creating such structures is *Structure creator*, described discussing structure creator input.

There is a difference between local (LBS) and central units, consisting in defining powers and calculating CAPEX costs. In particular, LBS units will report they powers differently, incorporating in the result the number of consumers ad fractions.

